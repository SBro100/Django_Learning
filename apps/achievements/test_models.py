"""Unit tests for achievements app models (Task 10.1.1)."""

from django.contrib.auth.models import User
from django.db import IntegrityError
from django.test import TestCase

from apps.achievements.models import Badge, LeaderboardEntry, UserBadge


class BadgeModelTests(TestCase):
    """Tests for the Badge model."""

    @classmethod
    def setUpTestData(cls):
        cls.badge = Badge.objects.create(
            name='First Steps', slug='first-steps',
            description='Complete your first module',
            icon='🎯', badge_type='module_completion',
            criteria={'modules_completed': 1}, points=10,
        )

    def test_str(self):
        self.assertEqual(str(self.badge), 'First Steps')

    def test_name_unique(self):
        with self.assertRaises(IntegrityError):
            Badge.objects.create(
                name='First Steps', slug='first-steps-dup',
                description='dup', icon='x',
                badge_type='module_completion',
                criteria={'modules_completed': 1},
            )

    def test_slug_unique(self):
        with self.assertRaises(IntegrityError):
            Badge.objects.create(
                name='First Steps Dup', slug='first-steps',
                description='dup', icon='x',
                badge_type='module_completion',
                criteria={'modules_completed': 1},
            )

    def test_points_default(self):
        badge = Badge.objects.create(
            name='No Points', slug='no-points',
            description='test', icon='x',
            badge_type='special', criteria={},
        )
        self.assertEqual(badge.points, 0)

    def test_badge_type_choices(self):
        valid = [c[0] for c in Badge.BADGE_TYPE_CHOICES]
        self.assertEqual(
            valid,
            ['module_completion', 'level_completion', 'streak', 'special'],
        )

    def test_criteria_is_json(self):
        self.assertIsInstance(self.badge.criteria, dict)
        self.assertEqual(self.badge.criteria['modules_completed'], 1)


class UserBadgeModelTests(TestCase):
    """Tests for the UserBadge model."""

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username='earner', password='testpass123',
        )
        cls.badge = Badge.objects.create(
            name='Test Badge', slug='test-badge',
            description='test', icon='🏅',
            badge_type='module_completion',
            criteria={'modules_completed': 1}, points=10,
        )
        cls.user_badge = UserBadge.objects.create(
            user=cls.user, badge=cls.badge,
        )

    def test_str(self):
        self.assertEqual(
            str(self.user_badge), f'{self.user} - Test Badge',
        )

    def test_unique_together_user_badge(self):
        with self.assertRaises(IntegrityError):
            UserBadge.objects.create(user=self.user, badge=self.badge)

    def test_earned_at_auto(self):
        self.assertIsNotNone(self.user_badge.earned_at)

    def test_user_cascade_delete(self):
        user2 = User.objects.create_user(username='temp', password='pass')
        UserBadge.objects.create(user=user2, badge=self.badge)
        user2.delete()
        self.assertFalse(
            UserBadge.objects.filter(user__username='temp').exists()
        )

    def test_badge_cascade_delete(self):
        badge2 = Badge.objects.create(
            name='Temp Badge', slug='temp-badge',
            description='temp', icon='x',
            badge_type='special', criteria={},
        )
        UserBadge.objects.create(user=self.user, badge=badge2)
        badge2.delete()
        self.assertFalse(
            UserBadge.objects.filter(badge__slug='temp-badge').exists()
        )


class LeaderboardEntryModelTests(TestCase):
    """Tests for the LeaderboardEntry model."""

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username='leader', password='testpass123',
        )
        cls.entry = LeaderboardEntry.objects.create(
            user=cls.user, total_points=100,
            modules_completed=5, rank=1,
        )

    def test_str(self):
        self.assertEqual(str(self.entry), f'#1 - {self.user}')

    def test_one_to_one_user(self):
        with self.assertRaises(IntegrityError):
            LeaderboardEntry.objects.create(
                user=self.user, total_points=50, rank=2,
            )

    def test_defaults(self):
        user2 = User.objects.create_user(username='def', password='pass')
        entry = LeaderboardEntry.objects.create(user=user2)
        self.assertEqual(entry.total_points, 0)
        self.assertEqual(entry.modules_completed, 0)
        self.assertEqual(entry.rank, 0)

    def test_last_updated_auto(self):
        self.assertIsNotNone(self.entry.last_updated)

    def test_indexes(self):
        index_fields = [idx.fields for idx in LeaderboardEntry._meta.indexes]
        self.assertIn(['total_points'], index_fields)
        self.assertIn(['rank'], index_fields)

    def test_user_cascade_delete(self):
        user2 = User.objects.create_user(username='temp3', password='pass')
        LeaderboardEntry.objects.create(user=user2, total_points=10, rank=99)
        user2.delete()
        self.assertFalse(
            LeaderboardEntry.objects.filter(user__username='temp3').exists()
        )
