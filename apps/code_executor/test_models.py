"""Unit tests for code_executor app models (Task 10.1.1)."""

from django.contrib.auth.models import User
from django.test import TestCase

from apps.code_executor.models import CodeExecution


class CodeExecutionModelTests(TestCase):
    """Tests for the CodeExecution model."""

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username='coder', password='testpass123',
        )
        cls.execution = CodeExecution.objects.create(
            user=cls.user, code='print("hello")',
            language='python', status='success',
            output='hello\n', execution_time=0.05,
        )

    def test_str(self):
        result = str(self.execution)
        self.assertIn('coder', result)
        self.assertIn('success', result)

    def test_status_choices(self):
        valid = [c[0] for c in CodeExecution.STATUS_CHOICES]
        self.assertEqual(
            valid, ['pending', 'running', 'success', 'error', 'timeout'],
        )

    def test_language_default(self):
        ex = CodeExecution.objects.create(
            user=self.user, code='x = 1', status='success',
        )
        self.assertEqual(ex.language, 'python')

    def test_output_blank(self):
        ex = CodeExecution.objects.create(
            user=self.user, code='x = 1', status='success',
        )
        self.assertEqual(ex.output, '')

    def test_error_message_blank(self):
        ex = CodeExecution.objects.create(
            user=self.user, code='x = 1', status='success',
        )
        self.assertEqual(ex.error_message, '')

    def test_execution_time_default(self):
        ex = CodeExecution.objects.create(
            user=self.user, code='x = 1', status='success',
        )
        self.assertEqual(ex.execution_time, 0)

    def test_created_at_auto(self):
        self.assertIsNotNone(self.execution.created_at)

    def test_ordering(self):
        self.assertEqual(CodeExecution._meta.ordering, ['-created_at'])

    def test_indexes(self):
        index_fields = [idx.fields for idx in CodeExecution._meta.indexes]
        self.assertIn(['user', 'created_at'], index_fields)
        self.assertIn(['status'], index_fields)

    def test_user_cascade_delete(self):
        user2 = User.objects.create_user(username='temp', password='pass')
        CodeExecution.objects.create(
            user=user2, code='pass', status='success',
        )
        user2.delete()
        self.assertFalse(
            CodeExecution.objects.filter(user__username='temp').exists()
        )
