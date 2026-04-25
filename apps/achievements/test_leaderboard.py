"""Tests for leaderboard calculation logic."""

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from apps.achievements.leaderboard import recalculate_all_ranks, update_leaderboard
from apps.achievements.models import Badge, LeaderboardEntry, UserBadge
from apps.core.models import Category, Module
from apps.progress.models import UserProgress

User = get_user_model()


class LeaderboardTestMixin:
    """Shared helpers for leaderboard tests."""

    def setUp(self):
        self.category = Category.objects.create(
            name='General', slug='general', icon='📦',
            description='General', order=0,
        )

    def _make_user(self, username):
        return User.objects.create_user(username=username, password='testpass123')

    def _make_module(self, slug, difficulty='beginner'):
        return Module.objects.create(
            title=slug.replace('-', ' ').title(),
            slug=slug,
            description='test',
            category=self.category,
            difficulty=difficulty,
            estimated_time=10,
            is_published=True,
        )

    def _make_badge(self, slug, points=10):
        return Badge.objects.create(
            name=slug.replace('-', ' ').title(),
            slug=slug,
            description='test badge',
            icon='🏅',
            badge_type='module_completion',
            criteria={'modules_completed': 1},
            points=points,
        )


class UpdateLeaderboardTests(LeaderboardTestMixin, TestCase):
    """Tests for update_leaderboard()."""

    def test_creates_entry_for_new_user(self):
        user = self._make_user('alice')
        entry = update_leaderboard(user)

        self.assertEqual(entry.user, user)
        self.assertEqual(entry.total_points, 0)
        self.assertEqual(entry.modules_completed, 0)

    def test_calculates_total_points_from_badges(self):
        user = self._make_user('bob')
        b1 = self._make_badge('badge-a', points=10)
        b2 = self._make_badge('badge-b', points=25)
        UserBadge.objects.create(user=user, badge=b1)
        UserBadge.objects.create(user=user, badge=b2)

        entry = update_leaderboard(user)
        self.assertEqual(entry.total_points, 35)

    def test_calculates_modules_completed(self):
        user = self._make_user('carol')
        m1 = self._make_module('mod-1')
        m2 = self._make_module('mod-2')
        UserProgress.objects.create(user=user, module=m1, status='completed',
                                    completed_at=timezone.now())
        UserProgress.objects.create(user=user, module=m2, status='in_progress')

        entry = update_leaderboard(user)
        self.assertEqual(entry.modules_completed, 1)

    def test_updates_existing_entry(self):
        user = self._make_user('dave')
        entry = update_leaderboard(user)
        self.assertEqual(entry.total_points, 0)

        badge = self._make_badge('badge-c', points=50)
        UserBadge.objects.create(user=user, badge=badge)

        entry = update_leaderboard(user)
        self.assertEqual(entry.total_points, 50)
        # Should still be the same DB row
        self.assertEqual(LeaderboardEntry.objects.filter(user=user).count(), 1)


class RecalculateAllRanksTests(LeaderboardTestMixin, TestCase):
    """Tests for recalculate_all_ranks()."""

    def test_assigns_correct_ranks(self):
        u1 = self._make_user('first')
        u2 = self._make_user('second')
        u3 = self._make_user('third')

        LeaderboardEntry.objects.create(user=u1, total_points=100, modules_completed=5)
        LeaderboardEntry.objects.create(user=u2, total_points=50, modules_completed=3)
        LeaderboardEntry.objects.create(user=u3, total_points=75, modules_completed=4)

        count = recalculate_all_ranks()
        self.assertEqual(count, 3)

        self.assertEqual(LeaderboardEntry.objects.get(user=u1).rank, 1)
        self.assertEqual(LeaderboardEntry.objects.get(user=u3).rank, 2)
        self.assertEqual(LeaderboardEntry.objects.get(user=u2).rank, 3)

    def test_tied_points_uses_modules_completed_as_tiebreaker(self):
        u1 = self._make_user('alpha')
        u2 = self._make_user('beta')

        LeaderboardEntry.objects.create(user=u1, total_points=50, modules_completed=3)
        LeaderboardEntry.objects.create(user=u2, total_points=50, modules_completed=5)

        recalculate_all_ranks()

        self.assertEqual(LeaderboardEntry.objects.get(user=u2).rank, 1)
        self.assertEqual(LeaderboardEntry.objects.get(user=u1).rank, 2)

    def test_tied_scores_get_sequential_ranks_no_gaps(self):
        u1 = self._make_user('one')
        u2 = self._make_user('two')
        u3 = self._make_user('three')

        # u1 and u2 are completely tied
        LeaderboardEntry.objects.create(user=u1, total_points=50, modules_completed=3)
        LeaderboardEntry.objects.create(user=u2, total_points=50, modules_completed=3)
        LeaderboardEntry.objects.create(user=u3, total_points=10, modules_completed=1)

        recalculate_all_ranks()

        ranks = sorted(
            LeaderboardEntry.objects.values_list('rank', flat=True)
        )
        # Sequential: 1, 2, 3 — no gaps
        self.assertEqual(ranks, [1, 2, 3])

    def test_empty_leaderboard(self):
        count = recalculate_all_ranks()
        self.assertEqual(count, 0)


class SignalTriggersLeaderboardUpdateTests(LeaderboardTestMixin, TestCase):
    """Test that the post_save signal on UserProgress updates the leaderboard."""

    def test_completing_module_creates_leaderboard_entry(self):
        user = self._make_user('signaluser')
        module = self._make_module('sig-mod')

        # Create a badge that will be awarded on 1 completion
        Badge.objects.create(
            name='First Steps', slug='first-steps-sig',
            description='Complete 1 module', icon='🎯',
            badge_type='module_completion',
            criteria={'modules_completed': 1}, points=10,
        )

        # Completing a module triggers the signal
        UserProgress.objects.create(
            user=user, module=module, status='completed',
            completed_at=timezone.now(),
        )

        # Leaderboard entry should exist with correct values
        entry = LeaderboardEntry.objects.get(user=user)
        self.assertEqual(entry.total_points, 10)
        self.assertEqual(entry.modules_completed, 1)
        self.assertGreaterEqual(entry.rank, 1)
