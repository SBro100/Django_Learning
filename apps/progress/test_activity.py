"""Tests for the centralized activity logging helper (Task 8.1.3)."""

from django.contrib.auth.models import User
from django.test import TestCase

from apps.core.models import Category, Module
from apps.progress.activity import (
    BADGE_EARNED,
    CODE_EXECUTED,
    MODULE_ACCESSED,
    MODULE_COMPLETED,
    MODULE_STARTED,
    log_activity,
)
from apps.progress.models import ActivityLog


class LogActivityTests(TestCase):
    """Tests for ``log_activity`` helper."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='tester', password='testpass123'
        )
        self.category = Category.objects.create(
            name='Core', slug='core', icon='star',
            description='Core category', order=1,
        )
        self.module = Module.objects.create(
            title='Test Module', slug='test-module',
            description='A test module', category=self.category,
            difficulty='beginner', estimated_time=10, order=1,
        )

    def test_log_activity_creates_entry(self):
        entry = log_activity(self.user, MODULE_STARTED, module=self.module)
        self.assertIsInstance(entry, ActivityLog)
        self.assertEqual(entry.user, self.user)
        self.assertEqual(entry.activity_type, MODULE_STARTED)
        self.assertEqual(entry.module, self.module)

    def test_log_activity_without_module(self):
        entry = log_activity(self.user, CODE_EXECUTED)
        self.assertIsNone(entry.module)
        self.assertEqual(entry.activity_type, CODE_EXECUTED)

    def test_log_activity_with_details(self):
        details = {'status': 'success', 'execution_time': 0.42}
        entry = log_activity(self.user, CODE_EXECUTED, details=details)
        self.assertEqual(entry.details, details)

    def test_log_activity_defaults_details_to_empty_dict(self):
        entry = log_activity(self.user, MODULE_ACCESSED)
        self.assertEqual(entry.details, {})

    def test_log_activity_returns_persisted_entry(self):
        entry = log_activity(self.user, BADGE_EARNED, details={'badge': 'first'})
        self.assertIsNotNone(entry.pk)
        self.assertEqual(ActivityLog.objects.filter(pk=entry.pk).count(), 1)

    def test_constants_are_strings(self):
        for const in (MODULE_STARTED, MODULE_COMPLETED, MODULE_ACCESSED,
                      CODE_EXECUTED, BADGE_EARNED):
            self.assertIsInstance(const, str)


class CodeExecutionActivityLogTests(TestCase):
    """Verify that code execution creates an ActivityLog entry."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='coder', password='testpass123'
        )

    def test_authenticated_execution_creates_activity_log(self):
        import json
        self.client.force_login(self.user)
        self.client.post(
            '/api/v1/execute/',
            data=json.dumps({'code': 'print("hello")'}),
            content_type='application/json',
        )
        entries = ActivityLog.objects.filter(
            user=self.user, activity_type=CODE_EXECUTED,
        )
        self.assertEqual(entries.count(), 1)
        self.assertEqual(entries.first().details['status'], 'success')

    def test_anonymous_execution_no_activity_log(self):
        import json
        self.client.post(
            '/api/v1/execute/',
            data=json.dumps({'code': 'print("anon")'}),
            content_type='application/json',
        )
        self.assertEqual(
            ActivityLog.objects.filter(activity_type=CODE_EXECUTED).count(), 0
        )
