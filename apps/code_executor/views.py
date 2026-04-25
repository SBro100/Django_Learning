"""Views for the code execution API."""

import json
import logging
import time

from django.http import JsonResponse
from django.views import View

from .executor import CodeSandbox
from .serializers import CodeExecutionSerializer

logger = logging.getLogger(__name__)

# Rate-limit settings
RATE_LIMIT_MAX = 10          # max executions …
RATE_LIMIT_WINDOW = 60       # … per this many seconds


class ExecuteCodeView(View):
    """
    POST /api/v1/execute/

    Accepts JSON ``{ "code": "..." }`` and returns
    ``{ "success": bool, "output": str, "error": str }``.

    * Session-based rate limiting (10 req / 60 s).
    * Logs executions to the DB for authenticated users,
      or to the Python logger for anonymous visitors.
    """

    http_method_names = ['post']

    # ------------------------------------------------------------------
    # POST handler
    # ------------------------------------------------------------------

    def post(self, request, *args, **kwargs):
        # --- rate limiting ---
        limited, retry_msg = self._check_rate_limit(request)
        if limited:
            return JsonResponse({'success': False, 'output': '', 'error': retry_msg}, status=429)

        # --- parse JSON body ---
        try:
            body = json.loads(request.body)
        except (json.JSONDecodeError, ValueError):
            return JsonResponse(
                {'success': False, 'output': '', 'error': 'Invalid JSON in request body.'},
                status=400,
            )

        # --- validate ---
        serializer = CodeExecutionSerializer(body)
        try:
            cleaned = serializer.validate()
        except ValueError as exc:
            return JsonResponse(
                {'success': False, 'output': '', 'error': str(exc)},
                status=400,
            )
        
        # --- check code size ---
        code = cleaned['code']
        if len(code) > 10000:  # 10KB limit
            return JsonResponse(
                {'success': False, 'output': '', 'error': 'Code size exceeds maximum limit of 10KB'},
                status=400,
            )

        # --- execute ---
        sandbox = CodeSandbox()
        result = sandbox.execute(cleaned['code'])

        # --- record the execution timestamp for rate limiting ---
        self._record_execution(request)

        # --- log ---
        self._log_execution(request, cleaned['code'], result)

        return JsonResponse({
            'success': result['success'],
            'output': result['output'],
            'error': result['error'],
            'execution_time': result.get('execution_time', 0.0),
        })

    # ------------------------------------------------------------------
    # Rate limiting helpers (session-based, no Redis needed)
    # ------------------------------------------------------------------

    @staticmethod
    def _check_rate_limit(request):
        """Return ``(is_limited, message)``."""
        now = time.time()
        timestamps = request.session.get('exec_timestamps', [])

        # Keep only timestamps within the window
        timestamps = [t for t in timestamps if now - t < RATE_LIMIT_WINDOW]
        request.session['exec_timestamps'] = timestamps

        if len(timestamps) >= RATE_LIMIT_MAX:
            return True, f'Rate limit exceeded. Please wait before running more code.'
        return False, ''

    @staticmethod
    def _record_execution(request):
        """Append the current timestamp to the session list."""
        now = time.time()
        timestamps = request.session.get('exec_timestamps', [])
        timestamps.append(now)
        request.session['exec_timestamps'] = timestamps
        request.session.modified = True

    # ------------------------------------------------------------------
    # Execution logging
    # ------------------------------------------------------------------

    @staticmethod
    def _log_execution(request, code, result):
        """
        Persist execution records for authenticated users (DB);
        log to Python logger for anonymous visitors.
        """
        status = 'success' if result['success'] else (
            'timeout' if 'timed out' in result.get('error', '') else 'error'
        )

        if request.user.is_authenticated:
            # Import here to avoid circular imports at module level
            from .models import CodeExecution
            from apps.progress.activity import log_activity, CODE_EXECUTED

            CodeExecution.objects.create(
                user=request.user,
                code=code,
                status=status,
                output=result.get('output', ''),
                error_message=result.get('error', ''),
                execution_time=result.get('execution_time', 0.0),
            )

            # Log to the centralised activity stream
            log_activity(
                user=request.user,
                activity_type=CODE_EXECUTED,
                details={
                    'status': status,
                    'execution_time': result.get('execution_time', 0.0),
                },
            )
        else:
            logger.info(
                'Anonymous code execution: status=%s, exec_time=%.4fs',
                status,
                result.get('execution_time', 0.0),
            )
