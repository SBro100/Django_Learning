"""Unit tests for progress app models (Task 10.1.1)."""

from django.contrib.auth.models import User
from django.db import IntegrityError
from django.test import TestCase

from apps.core.models import Category, Module
from apps.progress.models import ActivityLog, UserProgress


class UserProgressModelTests(TestCase):
    """Tests for the UserProgress model."""

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username='learner', password='testpass123',
        )
        cls.category = Category.objects.create(
            name='Core', slug='core', icon='star',
            description='Core', order=0,
        )
        cls.module = Module.objects.create(
            title='Test Module', slug='test-module',
            description='test', category=cls.category,
            difficulty='beginner', estimated_time=10, order=1,
        )
        cls.progress = UserProgress.objects.create(
            user=cls.user, module=cls.module, status='in_progress',
        )

    def test_str(self):
        self.assertEqual(
            str(self.progress),
            f'{self.user} - {self.module} (in_progress)',
        )

    def test_status_default(self):
        mod2 = Module.objects.create(
            title='Mod2', slug='mod2', description='m',
            category=self.category, difficulty='beginner',
            estimated_time=5,
        )
        p = UserProgress.objects.create(user=self.user, module=mod2)
        self.assertEqual(p.status, 'not_started')

    def test_unique_together_user_module(self):
        with self.assertRaises(IntegrityError):
            UserProgress.objects.create(
                user=self.user, module=self.module, status='completed',
            )

    def test_time_spent_default(self):
        self.assertEqual(self.progress.time_spent, 0)

    def test_started_at_nullable(self):
        self.assertIsNone(self.progress.started_at)

    def test_completed_at_nullable(self):
        self.assertIsNone(self.progress.completed_at)

    def test_status_choices(self):
        valid = [c[0] for c in UserProgress.STATUS_CHOICES]
        self.assertEqual(valid, ['not_started', 'in_progress', 'completed'])

    def test_verbose_name_plural(self):
        self.assertEqual(
            UserProgress._meta.verbose_name_plural, 'User progress',
        )

    def test_indexes(self):
        index_fields = [idx.fields for idx in UserProgress._meta.indexes]
        self.assertIn(['user', 'status'], index_fields)
        self.assertIn(['module', 'status'], index_fields)

    def test_user_cascade_delete(self):
        user2 = User.objects.create_user(username='temp', password='pass')
        mod = Module.objects.create(
            title='TempMod', slug='temp-mod', description='t',
            category=self.category, difficulty='beginner', estimated_time=5,
        )
        UserProgress.objects.create(user=user2, module=mod)
        user2.delete()
        self.assertFalse(
            UserProgress.objects.filter(module=mod).exists()
        )

    def test_module_cascade_delete(self):
        mod = Module.objects.create(
            title='DelMod', slug='del-mod', description='d',
            category=self.category, difficulty='beginner', estimated_time=5,
        )
        UserProgress.objects.create(user=self.user, module=mod)
        mod.delete()
        self.assertFalse(
            UserProgress.objects.filter(module__slug='del-mod').exists()
        )


class ActivityLogModelTests(TestCase):
    """Tests for the ActivityLog model."""

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username='logger', password='testpass123',
        )
        cls.category = Category.objects.create(
            name='Core', slug='core', icon='star',
            description='Core', order=0,
        )
        cls.module = Module.objects.create(
            title='Log Module', slug='log-module',
            description='test', category=cls.category,
            difficulty='beginner', estimated_time=10,
        )
        cls.log = ActivityLog.objects.create(
            user=cls.user, activity_type='module_started',
            module=cls.module, details={'status': 'in_progress'},
        )

    def test_str(self):
        self.assertEqual(str(self.log), f'{self.user} - module_started')

    def test_module_nullable(self):
        log = ActivityLog.objects.create(
            user=self.user, activity_type='code_executed',
        )
        self.assertIsNone(log.module)

    def test_details_default(self):
        log = ActivityLog.objects.create(
            user=self.user, activity_type='test',
        )
        self.assertEqual(log.details, {})

    def test_ordering(self):
        self.assertEqual(ActivityLog._meta.ordering, ['-created_at'])

    def test_indexes(self):
        index_fields = [idx.fields for idx in ActivityLog._meta.indexes]
        self.assertIn(['user', 'created_at'], index_fields)
        self.assertIn(['activity_type', 'created_at'], index_fields)

    def test_auto_now_add_created_at(self):
        self.assertIsNotNone(self.log.created_at)

    def test_user_cascade_delete(self):
        user2 = User.objects.create_user(username='temp2', password='pass')
        ActivityLog.objects.create(user=user2, activity_type='test')
        user2.delete()
        self.assertFalse(
            ActivityLog.objects.filter(user__username='temp2').exists()
        )

    def test_module_cascade_delete(self):
        mod = Module.objects.create(
            title='DelLog', slug='del-log', description='d',
            category=self.category, difficulty='beginner', estimated_time=5,
        )
        ActivityLog.objects.create(
            user=self.user, activity_type='test', module=mod,
        )
        mod.delete()
        # ActivityLog entries referencing the deleted module should be gone
        self.assertFalse(
            ActivityLog.objects.filter(module__slug='del-log').exists()
        )
