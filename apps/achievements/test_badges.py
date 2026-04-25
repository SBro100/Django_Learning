"""Tests for badge checking logic and check_and_award_badges."""

from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from apps.achievements.models import Badge, UserBadge, check_and_award_badges
from apps.code_executor.models import CodeExecution
from apps.core.models import Category, Module
from apps.progress.models import ActivityLog, UserProgress

User = get_user_model()


class BadgeCriteriaTestMixin:
    """Shared helpers for badge tests."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='learner', password='testpass123',
        )
        self.category = Category.objects.create(
            name='General', slug='general', icon='📦',
            description='General', order=0,
        )

    def _make_module(self, slug, difficulty='beginner', published=True):
        return Module.objects.create(
            title=slug.replace('-', ' ').title(),
            slug=slug,
            description='test',
            category=self.category,
            difficulty=difficulty,
            estimated_time=10,
            is_published=published,
        )

    def _complete_module(self, module):
        progress, _ = UserProgress.objects.get_or_create(
            user=self.user, module=module,
            defaults={'status': 'completed', 'completed_at': timezone.now()},
        )
        if progress.status != 'completed':
            progress.status = 'completed'
            progress.completed_at = timezone.now()
            progress.save()
        return progress


class ModuleCompletionBadgeTests(BadgeCriteriaTestMixin, TestCase):

    def test_numeric_threshold(self):
        badge = Badge.objects.create(
            name='First Steps', slug='first-steps',
            description='Complete 1 module', icon='🎯',
            badge_type='module_completion',
            criteria={'modules_completed': 1}, points=10,
        )
        m = self._make_module('mod-1')
        self.assertFalse(badge.check_criteria(self.user))
        self._complete_module(m)
        self.assertTrue(badge.check_criteria(self.user))

    def test_all_modules(self):
        badge = Badge.objects.create(
            name='Module Master', slug='module-master',
            description='All', icon='🏆',
            badge_type='module_completion',
            criteria={'modules_completed': 'all'}, points=100,
        )
        m1 = self._make_module('mod-a')
        m2 = self._make_module('mod-b')
        self._complete_module(m1)
        self.assertFalse(badge.check_criteria(self.user))
        self._complete_module(m2)
        self.assertTrue(badge.check_criteria(self.user))

    def test_unpublished_excluded_from_all(self):
        badge = Badge.objects.create(
            name='Module Master', slug='module-master',
            description='All', icon='🏆',
            badge_type='module_completion',
            criteria={'modules_completed': 'all'}, points=100,
        )
        m1 = self._make_module('pub')
        self._make_module('unpub', published=False)
        self._complete_module(m1)
        self.assertTrue(badge.check_criteria(self.user))


class LevelCompletionBadgeTests(BadgeCriteriaTestMixin, TestCase):

    def test_level_completion(self):
        badge = Badge.objects.create(
            name='Beginner Graduate', slug='beginner-grad',
            description='All beginner', icon='🌱',
            badge_type='level_completion',
            criteria={'difficulty': 'beginner', 'all_completed': True},
            points=50,
        )
        m1 = self._make_module('b1', 'beginner')
        m2 = self._make_module('b2', 'beginner')
        self._make_module('i1', 'intermediate')  # different level
        self._complete_module(m1)
        self.assertFalse(badge.check_criteria(self.user))
        self._complete_module(m2)
        self.assertTrue(badge.check_criteria(self.user))


class StreakBadgeTests(BadgeCriteriaTestMixin, TestCase):

    def _create_activity_at(self, dt):
        """Create an ActivityLog and force its created_at via update()."""
        entry = ActivityLog.objects.create(
            user=self.user, activity_type='module_completed',
        )
        ActivityLog.objects.filter(pk=entry.pk).update(created_at=dt)

    def test_streak_met(self):
        badge = Badge.objects.create(
            name='Consistent', slug='consistent',
            description='3 day streak', icon='🔥',
            badge_type='streak',
            criteria={'streak_days': 3}, points=30,
        )
        now = timezone.now()
        for i in range(3):
            self._create_activity_at(now - timedelta(days=i))
        self.assertTrue(badge.check_criteria(self.user))

    def test_streak_gap(self):
        badge = Badge.objects.create(
            name='Consistent', slug='consistent',
            description='3 day streak', icon='🔥',
            badge_type='streak',
            criteria={'streak_days': 3}, points=30,
        )
        now = timezone.now()
        # today and yesterday, then skip a day
        self._create_activity_at(now)
        self._create_activity_at(now - timedelta(days=1))
        self._create_activity_at(now - timedelta(days=3))  # gap on day 2
        self.assertFalse(badge.check_criteria(self.user))


class SpecialBadgeTests(BadgeCriteriaTestMixin, TestCase):

    def test_code_executions(self):
        badge = Badge.objects.create(
            name='Code Runner', slug='code-runner',
            description='10 executions', icon='⚡',
            badge_type='special',
            criteria={'code_executions': 10}, points=20,
        )
        for i in range(9):
            CodeExecution.objects.create(
                user=self.user, code='x', status='success',
            )
        self.assertFalse(badge.check_criteria(self.user))
        CodeExecution.objects.create(
            user=self.user, code='x', status='success',
        )
        self.assertTrue(badge.check_criteria(self.user))

    def test_explored_all_levels(self):
        badge = Badge.objects.create(
            name='Explorer', slug='explorer',
            description='All levels', icon='🧭',
            badge_type='special',
            criteria={'explored_all_levels': True}, points=15,
        )
        for diff in ('beginner', 'intermediate'):
            m = self._make_module(f'{diff}-m', diff)
            UserProgress.objects.create(
                user=self.user, module=m, status='in_progress',
            )
        self.assertFalse(badge.check_criteria(self.user))
        m = self._make_module('adv-m', 'advanced')
        UserProgress.objects.create(
            user=self.user, module=m, status='in_progress',
        )
        self.assertTrue(badge.check_criteria(self.user))


class CheckAndAwardBadgesTests(BadgeCriteriaTestMixin, TestCase):

    def test_awards_earned_badges(self):
        badge = Badge.objects.create(
            name='First Steps', slug='first-steps',
            description='1 module', icon='🎯',
            badge_type='module_completion',
            criteria={'modules_completed': 1}, points=10,
        )
        Badge.objects.create(
            name='Getting Started', slug='getting-started',
            description='3 modules', icon='🚀',
            badge_type='module_completion',
            criteria={'modules_completed': 3}, points=25,
        )
        m = self._make_module('m1')
        # The post_save signal on UserProgress triggers check_and_award_badges
        # automatically, so completing a module should award the badge.
        self._complete_module(m)

        self.assertTrue(
            UserBadge.objects.filter(
                user=self.user, badge__slug='first-steps',
            ).exists()
        )
        # 3-module badge should NOT be awarded yet
        self.assertFalse(
            UserBadge.objects.filter(
                user=self.user, badge__slug='getting-started',
            ).exists()
        )

    def test_does_not_double_award(self):
        badge = Badge.objects.create(
            name='First Steps', slug='first-steps',
            description='1 module', icon='🎯',
            badge_type='module_completion',
            criteria={'modules_completed': 1}, points=10,
        )
        m = self._make_module('m1')
        self._complete_module(m)  # signal awards badge
        # Explicit call should find nothing new
        awarded = check_and_award_badges(self.user)
        self.assertEqual(len(awarded), 0)
        self.assertEqual(
            UserBadge.objects.filter(user=self.user).count(), 1,
        )

    def test_logs_activity_on_award(self):
        Badge.objects.create(
            name='First Steps', slug='first-steps',
            description='1 module', icon='🎯',
            badge_type='module_completion',
            criteria={'modules_completed': 1}, points=10,
        )
        m = self._make_module('m1')
        self._complete_module(m)  # signal awards badge and logs activity
        self.assertTrue(
            ActivityLog.objects.filter(
                user=self.user, activity_type='badge_earned',
            ).exists()
        )
