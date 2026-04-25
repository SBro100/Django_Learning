"""Integration tests for the code execution pipeline (Task 10.2.2).

These tests exercise the FULL flow: HTTP request → view → sandbox →
DB record → activity log, verifying that all components work together.

Existing unit tests in test_api.py cover the endpoint, serializer,
rate limiting, and logging individually.  These integration tests
focus on cross-component behaviour and end-to-end accuracy.
"""

import json
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase, override_settings

from apps.code_executor.models import CodeExecution
from apps.progress.models import ActivityLog


EXECUTE_URL = '/api/v1/execute/'


def _post(client, code, **extra_payload):
    """Helper: POST code to the execute endpoint."""
    payload = {'code': code, **extra_payload}
    return client.post(
        EXECUTE_URL,
        data=json.dumps(payload),
        content_type='application/json',
    )


# ──────────────────────────────────────────────────────────────────
# 1. Full execution pipeline (end-to-end)
# ──────────────────────────────────────────────────────────────────

class TestFullExecutionPipeline(TestCase):
    """POST code → sandbox executes → response → DB record → activity log."""

    def setUp(self):
        self.user = User.objects.create_user('pipeline', password='pass1234')
        self.client.force_login(self.user)

    def test_successful_execution_creates_db_and_activity(self):
        resp = _post(self.client, 'print("integration")')
        self.assertEqual(resp.status_code, 200)

        data = resp.json()
        self.assertTrue(data['success'])
        self.assertIn('integration', data['output'])
        self.assertEqual(data['error'], '')
        self.assertGreater(data['execution_time'], 0)

        # DB record
        self.assertEqual(CodeExecution.objects.count(), 1)
        record = CodeExecution.objects.first()
        self.assertEqual(record.user, self.user)
        self.assertEqual(record.status, 'success')
        self.assertIn('integration', record.output)
        self.assertEqual(record.error_message, '')
        self.assertGreater(record.execution_time, 0)

        # Activity log
        logs = ActivityLog.objects.filter(
            user=self.user, activity_type='code_executed',
        )
        self.assertEqual(logs.count(), 1)
        self.assertEqual(logs.first().details['status'], 'success')

    def test_error_execution_creates_db_and_activity(self):
        resp = _post(self.client, '1/0')
        data = resp.json()
        self.assertFalse(data['success'])
        self.assertIn('ZeroDivisionError', data['error'])

        record = CodeExecution.objects.first()
        self.assertEqual(record.status, 'error')
        self.assertIn('ZeroDivisionError', record.error_message)

        log = ActivityLog.objects.filter(
            user=self.user, activity_type='code_executed',
        ).first()
        self.assertEqual(log.details['status'], 'error')


# ──────────────────────────────────────────────────────────────────
# 2. Forbidden code → validation error → DB record with error status
# ──────────────────────────────────────────────────────────────────

class TestForbiddenCodeIntegration(TestCase):
    """Forbidden code is caught by the sandbox, and the full chain records it."""

    def setUp(self):
        self.user = User.objects.create_user('forbidden', password='pass1234')
        self.client.force_login(self.user)

    def test_forbidden_import_returns_error_and_logs(self):
        resp = _post(self.client, 'import os')
        data = resp.json()

        self.assertEqual(resp.status_code, 200)
        self.assertFalse(data['success'])
        self.assertIn('not allowed', data['error'])

        record = CodeExecution.objects.first()
        self.assertEqual(record.status, 'error')
        self.assertIn('not allowed', record.error_message)

    def test_dangerous_builtin_returns_error_and_logs(self):
        resp = _post(self.client, 'eval("1+1")')
        data = resp.json()

        self.assertFalse(data['success'])
        self.assertIn('not allowed', data['error'])

        record = CodeExecution.objects.first()
        self.assertEqual(record.status, 'error')
        self.assertIn('not allowed', record.error_message)


# ──────────────────────────────────────────────────────────────────
# 3. Timeout integration
# ──────────────────────────────────────────────────────────────────

class TestTimeoutIntegration(TestCase):
    """Slow code → timeout → error response → DB record with timeout status."""

    def setUp(self):
        self.user = User.objects.create_user('timeout', password='pass1234')
        self.client.force_login(self.user)

    @patch('apps.code_executor.executor.CodeSandbox.TIMEOUT', 2)
    def test_timeout_creates_db_record_with_timeout_status(self):
        resp = _post(self.client, 'while True: pass')
        data = resp.json()

        self.assertEqual(resp.status_code, 200)
        self.assertFalse(data['success'])
        self.assertIn('timed out', data['error'])

        record = CodeExecution.objects.first()
        self.assertEqual(record.status, 'timeout')
        self.assertIn('timed out', record.error_message)
        self.assertGreaterEqual(record.execution_time, 1.0)

        log = ActivityLog.objects.filter(
            user=self.user, activity_type='code_executed',
        ).first()
        self.assertEqual(log.details['status'], 'timeout')


# ──────────────────────────────────────────────────────────────────
# 4. Rate limiting + execution logging
# ──────────────────────────────────────────────────────────────────

class TestRateLimitingAndLogging(TestCase):
    """Multiple executions are all logged; rate limit returns 429."""

    def setUp(self):
        self.user = User.objects.create_user('ratelimit', password='pass1234')
        self.client.force_login(self.user)

    @patch('apps.code_executor.views.RATE_LIMIT_MAX', 3)
    def test_all_executions_logged_then_rate_limited(self):
        # Execute 3 times (within limit)
        for i in range(3):
            resp = _post(self.client, f'print({i})')
            self.assertEqual(resp.status_code, 200)

        # All 3 should be logged in DB
        self.assertEqual(CodeExecution.objects.filter(user=self.user).count(), 3)
        self.assertEqual(
            ActivityLog.objects.filter(
                user=self.user, activity_type='code_executed',
            ).count(),
            3,
        )

        # 4th request should be rate-limited
        resp = _post(self.client, 'print("blocked")')
        self.assertEqual(resp.status_code, 429)
        data = resp.json()
        self.assertFalse(data['success'])
        self.assertIn('Rate limit', data['error'])

        # Rate-limited request should NOT create a new DB record
        self.assertEqual(CodeExecution.objects.filter(user=self.user).count(), 3)


# ──────────────────────────────────────────────────────────────────
# 5. Anonymous vs authenticated execution
# ──────────────────────────────────────────────────────────────────

class TestAnonymousVsAuthenticated(TestCase):
    """Anonymous: no DB/activity records.  Authenticated: both created."""

    def test_anonymous_no_db_no_activity(self):
        resp = _post(self.client, 'print("anon")')
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(resp.json()['success'])

        self.assertEqual(CodeExecution.objects.count(), 0)
        self.assertEqual(
            ActivityLog.objects.filter(activity_type='code_executed').count(), 0,
        )

    def test_authenticated_creates_db_and_activity(self):
        user = User.objects.create_user('authuser', password='pass1234')
        self.client.force_login(user)

        resp = _post(self.client, 'print("auth")')
        self.assertEqual(resp.status_code, 200)

        self.assertEqual(CodeExecution.objects.count(), 1)
        self.assertEqual(
            ActivityLog.objects.filter(
                user=user, activity_type='code_executed',
            ).count(),
            1,
        )

    def test_anonymous_then_authenticated_only_auth_logged(self):
        """Run once anonymously, then log in and run again."""
        _post(self.client, 'print("anon")')
        self.assertEqual(CodeExecution.objects.count(), 0)

        user = User.objects.create_user('mixed', password='pass1234')
        self.client.force_login(user)
        _post(self.client, 'print("logged_in")')

        self.assertEqual(CodeExecution.objects.count(), 1)
        self.assertEqual(CodeExecution.objects.first().user, user)


# ──────────────────────────────────────────────────────────────────
# 6. Execution result accuracy
# ──────────────────────────────────────────────────────────────────

class TestExecutionResultAccuracy(TestCase):
    """Verify output, error, execution_time, and success across scenarios."""

    def test_success_fields_accurate(self):
        resp = _post(self.client, 'print(2 + 3)')
        data = resp.json()

        self.assertTrue(data['success'])
        self.assertIn('5', data['output'])
        self.assertEqual(data['error'], '')
        self.assertIsInstance(data['execution_time'], float)
        self.assertGreater(data['execution_time'], 0)

    def test_error_fields_accurate(self):
        resp = _post(self.client, 'raise ValueError("boom")')
        data = resp.json()

        self.assertFalse(data['success'])
        self.assertIn('ValueError', data['error'])
        self.assertIn('boom', data['error'])
        self.assertEqual(data['output'], '')
        self.assertGreater(data['execution_time'], 0)

    @patch('apps.code_executor.executor.CodeSandbox.TIMEOUT', 2)
    def test_timeout_fields_accurate(self):
        resp = _post(self.client, 'while True: pass')
        data = resp.json()

        self.assertFalse(data['success'])
        self.assertIn('timed out', data['error'])
        self.assertEqual(data['output'], '')
        self.assertGreaterEqual(data['execution_time'], 1.0)

    def test_multiline_output_preserved(self):
        code = 'for i in range(3):\n    print(f"line {i}")'
        resp = _post(self.client, code)
        data = resp.json()

        self.assertTrue(data['success'])
        self.assertIn('line 0', data['output'])
        self.assertIn('line 1', data['output'])
        self.assertIn('line 2', data['output'])

    def test_response_contains_all_required_keys(self):
        resp = _post(self.client, 'pass')
        data = resp.json()
        self.assertSetEqual(
            set(data.keys()),
            {'success', 'output', 'error', 'execution_time'},
        )

    def test_validation_error_returns_zero_execution_time(self):
        """Forbidden code is caught before execution, so time should be 0."""
        resp = _post(self.client, 'import os')
        data = resp.json()

        self.assertFalse(data['success'])
        self.assertEqual(data['execution_time'], 0.0)
