"""Tests for the code execution API (Task 4.2)."""

import json
import time
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase, RequestFactory, override_settings

from apps.code_executor.serializers import CodeExecutionSerializer
from apps.code_executor.views import ExecuteCodeView, RATE_LIMIT_MAX, RATE_LIMIT_WINDOW


# ---------------------------------------------------------------------------
# 4.2.2 – CodeExecutionSerializer
# ---------------------------------------------------------------------------

class TestCodeExecutionSerializer(TestCase):
    """Validates the lightweight serializer / validator."""

    def test_valid_code(self):
        s = CodeExecutionSerializer({'code': 'print("hi")'})
        cleaned = s.validate()
        self.assertEqual(cleaned['code'], 'print("hi")')

    def test_missing_code_raises(self):
        with self.assertRaises(ValueError):
            CodeExecutionSerializer({}).validate()

    def test_empty_code_raises(self):
        with self.assertRaises(ValueError):
            CodeExecutionSerializer({'code': '   '}).validate()

    def test_non_string_code_raises(self):
        with self.assertRaises(ValueError):
            CodeExecutionSerializer({'code': 123}).validate()

    def test_code_too_long_raises(self):
        long_code = 'x' * (CodeExecutionSerializer.MAX_CODE_LENGTH + 1)
        with self.assertRaises(ValueError):
            CodeExecutionSerializer({'code': long_code}).validate()

    def test_code_at_max_length_ok(self):
        code = 'x' * CodeExecutionSerializer.MAX_CODE_LENGTH
        cleaned = CodeExecutionSerializer({'code': code}).validate()
        self.assertEqual(len(cleaned['code']), CodeExecutionSerializer.MAX_CODE_LENGTH)

    def test_optional_module_slug(self):
        cleaned = CodeExecutionSerializer({'code': 'pass', 'module_slug': 'intro'}).validate()
        self.assertEqual(cleaned['module_slug'], 'intro')

    def test_optional_demo_type(self):
        cleaned = CodeExecutionSerializer({'code': 'pass', 'demo_type': 'model_builder'}).validate()
        self.assertEqual(cleaned['demo_type'], 'model_builder')

    def test_invalid_module_slug_type(self):
        with self.assertRaises(ValueError):
            CodeExecutionSerializer({'code': 'pass', 'module_slug': 42}).validate()

    def test_invalid_demo_type_type(self):
        with self.assertRaises(ValueError):
            CodeExecutionSerializer({'code': 'pass', 'demo_type': []}).validate()


# ---------------------------------------------------------------------------
# 4.2.1 – Execute endpoint
# ---------------------------------------------------------------------------

@override_settings(
    DATABASES={'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': ':memory:'}},
    CACHES={'default': {'BACKEND': 'django.core.cache.backends.locmem.LocMemCache'}},
)
class TestExecuteCodeView(TestCase):
    """Integration tests for POST /api/v1/execute/."""

    def _post(self, payload, **extra):
        return self.client.post(
            '/api/v1/execute/',
            data=json.dumps(payload),
            content_type='application/json',
            **extra,
        )

    def test_successful_execution(self):
        resp = self._post({'code': 'print("hello")'})
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertTrue(data['success'])
        self.assertIn('hello', data['output'])
        self.assertEqual(data['error'], '')

    def test_execution_error_returns_200_with_error(self):
        resp = self._post({'code': '1/0'})
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertFalse(data['success'])
        self.assertIn('ZeroDivisionError', data['error'])

    def test_missing_code_returns_400(self):
        resp = self._post({})
        self.assertEqual(resp.status_code, 400)
        data = resp.json()
        self.assertFalse(data['success'])

    def test_empty_code_returns_400(self):
        resp = self._post({'code': ''})
        self.assertEqual(resp.status_code, 400)

    def test_invalid_json_returns_400(self):
        resp = self.client.post(
            '/api/v1/execute/',
            data='not json',
            content_type='application/json',
        )
        self.assertEqual(resp.status_code, 400)

    def test_get_not_allowed(self):
        resp = self.client.get('/api/v1/execute/')
        self.assertEqual(resp.status_code, 405)

    def test_response_keys(self):
        resp = self._post({'code': 'pass'})
        data = resp.json()
        self.assertSetEqual(set(data.keys()), {'success', 'output', 'error', 'execution_time'})


# ---------------------------------------------------------------------------
# 4.2.3 – Rate limiting
# ---------------------------------------------------------------------------

@override_settings(
    DATABASES={'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': ':memory:'}},
    CACHES={'default': {'BACKEND': 'django.core.cache.backends.locmem.LocMemCache'}},
)
class TestRateLimiting(TestCase):
    """Session-based rate limiting for code execution."""

    def _post(self, payload):
        return self.client.post(
            '/api/v1/execute/',
            data=json.dumps(payload),
            content_type='application/json',
        )

    def test_under_limit_succeeds(self):
        """First request should succeed."""
        resp = self._post({'code': 'print(1)'})
        self.assertEqual(resp.status_code, 200)

    @patch('apps.code_executor.views.RATE_LIMIT_MAX', 2)
    def test_exceeding_limit_returns_429(self):
        """After exceeding the limit, requests get 429."""
        # Use up the limit
        for _ in range(2):
            resp = self._post({'code': 'print(1)'})
            self.assertEqual(resp.status_code, 200)

        # Next request should be rate-limited
        resp = self._post({'code': 'print(1)'})
        self.assertEqual(resp.status_code, 429)
        data = resp.json()
        self.assertFalse(data['success'])
        self.assertIn('Rate limit', data['error'])


# ---------------------------------------------------------------------------
# 4.2.4 – Execution logging
# ---------------------------------------------------------------------------

@override_settings(
    DATABASES={'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': ':memory:'}},
    CACHES={'default': {'BACKEND': 'django.core.cache.backends.locmem.LocMemCache'}},
)
class TestExecutionLogging(TestCase):
    """Execution logging for authenticated and anonymous users."""

    def _post(self, payload):
        return self.client.post(
            '/api/v1/execute/',
            data=json.dumps(payload),
            content_type='application/json',
        )

    def test_authenticated_user_creates_db_record(self):
        from apps.code_executor.models import CodeExecution

        user = User.objects.create_user('tester', password='pass1234')
        self.client.force_login(user)

        self._post({'code': 'print("logged")'})

        self.assertEqual(CodeExecution.objects.count(), 1)
        record = CodeExecution.objects.first()
        self.assertEqual(record.user, user)
        self.assertEqual(record.status, 'success')
        self.assertIn('logged', record.output)

    def test_anonymous_user_does_not_create_db_record(self):
        from apps.code_executor.models import CodeExecution

        self._post({'code': 'print("anon")'})
        self.assertEqual(CodeExecution.objects.count(), 0)

    def test_error_execution_logged_with_error_status(self):
        from apps.code_executor.models import CodeExecution

        user = User.objects.create_user('tester2', password='pass1234')
        self.client.force_login(user)

        self._post({'code': '1/0'})

        record = CodeExecution.objects.first()
        self.assertEqual(record.status, 'error')
        self.assertIn('ZeroDivisionError', record.error_message)
