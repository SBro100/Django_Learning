"""Tests for achievements views (check_badges endpoint)."""

from django.contrib.auth import get_user_model
from django.test import TestCase, RequestFactory
from django.test.client import Client
from django.utils import timezone

from apps.achievements.models import Badge, UserBadge
from apps.core.models import Category, Module

User = get_user_model()


class CheckBadgesViewTests(TestCase):
    """Tests for the GET /achievements/check/ endpoint."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='learner', password='testpass123',
        )
        self.client = Client()
        self.client.login(username='learner', password='testpass123')
        self.category = Category.objects.create(
            name='General', slug='general', icon='📦',
            description='General', order=0,
        )

    def _make_badge(self, name, slug, icon='🏅'):
        return Badge.objects.create(
            name=name, slug=slug, description=f'{name} desc',
            icon=icon, badge_type='module_completion',
            criteria={'modules_completed': 1}, points=10,
        )

    def test_requires_login(self):
        self.client.logout()
        resp = self.client.get('/achievements/check/')
        # Should redirect to login
        self.assertEqual(resp.status_code, 302)

    def test_returns_empty_when_no_badges(self):
        resp = self.client.get('/achievements/check/')
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data['badges'], [])

    def test_returns_unnotified_badges(self):
        badge = self._make_badge('First Steps', 'first-steps', '🎯')
        UserBadge.objects.create(user=self.user, badge=badge)

        resp = self.client.get('/achievements/check/')
        data = resp.json()
        self.assertEqual(len(data['badges']), 1)
        self.assertEqual(data['badges'][0]['name'], 'First Steps')
        self.assertEqual(data['badges'][0]['icon'], '🎯')

    def test_does_not_return_already_notified_badges(self):
        badge = self._make_badge('First Steps', 'first-steps')
        UserBadge.objects.create(user=self.user, badge=badge)

        # First call marks them as notified
        self.client.get('/achievements/check/')
        # Second call should return empty
        resp = self.client.get('/achievements/check/')
        data = resp.json()
        self.assertEqual(data['badges'], [])

    def test_returns_multiple_unnotified_badges(self):
        b1 = self._make_badge('Badge A', 'badge-a', '🥇')
        b2 = self._make_badge('Badge B', 'badge-b', '🥈')
        UserBadge.objects.create(user=self.user, badge=b1)
        UserBadge.objects.create(user=self.user, badge=b2)

        resp = self.client.get('/achievements/check/')
        data = resp.json()
        self.assertEqual(len(data['badges']), 2)
        names = {b['name'] for b in data['badges']}
        self.assertEqual(names, {'Badge A', 'Badge B'})


class AchievementsPageTests(TestCase):
    """Tests for the GET /achievements/ page."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='learner', password='testpass123',
        )
        self.client = Client()
        self.client.login(username='learner', password='testpass123')
        self.category = Category.objects.create(
            name='General', slug='general', icon='📦',
            description='General', order=0,
        )

    def _make_badge(self, name, slug, badge_type='module_completion', icon='🏅', points=10):
        return Badge.objects.create(
            name=name, slug=slug, description=f'{name} desc',
            icon=icon, badge_type=badge_type,
            criteria={'modules_completed': 1}, points=points,
        )

    def test_requires_login(self):
        self.client.logout()
        resp = self.client.get('/achievements/')
        self.assertEqual(resp.status_code, 302)

    def test_renders_page(self):
        resp = self.client.get('/achievements/')
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Achievements')

    def test_context_with_no_badges(self):
        resp = self.client.get('/achievements/')
        self.assertEqual(resp.context['earned_count'], 0)
        self.assertEqual(resp.context['total_badges'], 0)
        self.assertEqual(resp.context['total_points'], 0)

    def test_context_with_earned_badges(self):
        b1 = self._make_badge('First Steps', 'first-steps', points=10)
        b2 = self._make_badge('Getting Started', 'getting-started', points=25)
        UserBadge.objects.create(user=self.user, badge=b1)

        resp = self.client.get('/achievements/')
        self.assertEqual(resp.context['earned_count'], 1)
        self.assertEqual(resp.context['total_badges'], 2)
        self.assertEqual(resp.context['total_points'], 10)
        self.assertIn(b1.pk, resp.context['earned_badges'])
        self.assertNotIn(b2.pk, resp.context['earned_badges'])

    def test_badges_grouped_by_type(self):
        self._make_badge('B1', 'b1', badge_type='module_completion')
        self._make_badge('B2', 'b2', badge_type='streak')

        resp = self.client.get('/achievements/')
        by_type = resp.context['badges_by_type']
        self.assertIn('module_completion', by_type)
        self.assertIn('streak', by_type)
        self.assertEqual(len(by_type['module_completion']['badges']), 1)
        self.assertEqual(len(by_type['streak']['badges']), 1)

    def test_earned_badge_shows_date(self):
        badge = self._make_badge('First Steps', 'first-steps')
        UserBadge.objects.create(user=self.user, badge=badge)

        resp = self.client.get('/achievements/')
        self.assertContains(resp, 'Earned')

    def test_locked_badge_shows_lock(self):
        self._make_badge('First Steps', 'first-steps')

        resp = self.client.get('/achievements/')
        # The lock SVG path is present for unearned badges
        self.assertContains(resp, 'M12 15v2m-6 4h12')


from apps.achievements.models import LeaderboardEntry


class LeaderboardPageTests(TestCase):
    """Tests for the GET /achievements/leaderboard/ page."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='learner', password='testpass123',
        )
        self.client = Client()

    def test_accessible_without_login(self):
        resp = self.client.get('/achievements/leaderboard/')
        self.assertEqual(resp.status_code, 200)

    def test_renders_page_title(self):
        resp = self.client.get('/achievements/leaderboard/')
        self.assertContains(resp, 'Leaderboard')

    def test_empty_leaderboard(self):
        resp = self.client.get('/achievements/leaderboard/')
        self.assertEqual(resp.context['total_learners'], 0)
        self.assertEqual(len(resp.context['entries']), 0)
        self.assertContains(resp, 'No learners on the leaderboard yet')

    def test_entries_ordered_by_rank(self):
        u1 = User.objects.create_user(username='top', password='pass')
        u2 = User.objects.create_user(username='second', password='pass')
        LeaderboardEntry.objects.create(user=u1, total_points=100, modules_completed=5, rank=1)
        LeaderboardEntry.objects.create(user=u2, total_points=50, modules_completed=3, rank=2)

        resp = self.client.get('/achievements/leaderboard/')
        entries = list(resp.context['entries'])
        self.assertEqual(len(entries), 2)
        self.assertEqual(entries[0].user.username, 'top')
        self.assertEqual(entries[1].user.username, 'second')

    def test_total_learners_count(self):
        u1 = User.objects.create_user(username='a', password='pass')
        u2 = User.objects.create_user(username='b', password='pass')
        LeaderboardEntry.objects.create(user=u1, total_points=10, rank=1)
        LeaderboardEntry.objects.create(user=u2, total_points=5, rank=2)

        resp = self.client.get('/achievements/leaderboard/')
        self.assertEqual(resp.context['total_learners'], 2)

    def test_current_user_entry_when_logged_in(self):
        self.client.login(username='learner', password='testpass123')
        LeaderboardEntry.objects.create(user=self.user, total_points=42, rank=1)

        resp = self.client.get('/achievements/leaderboard/')
        self.assertIsNotNone(resp.context['current_user_entry'])
        self.assertEqual(resp.context['current_user_entry'].total_points, 42)

    def test_current_user_entry_none_when_anonymous(self):
        resp = self.client.get('/achievements/leaderboard/')
        self.assertIsNone(resp.context['current_user_entry'])

    def test_current_user_entry_none_when_no_entry(self):
        self.client.login(username='learner', password='testpass123')
        resp = self.client.get('/achievements/leaderboard/')
        self.assertIsNone(resp.context['current_user_entry'])

    def test_medal_emojis_for_top_3(self):
        for i, name in enumerate(['gold', 'silver', 'bronze'], start=1):
            u = User.objects.create_user(username=name, password='pass')
            LeaderboardEntry.objects.create(user=u, total_points=100 - i * 10, rank=i)

        resp = self.client.get('/achievements/leaderboard/')
        content = resp.content.decode()
        self.assertIn('🥇', content)
        self.assertIn('🥈', content)
        self.assertIn('🥉', content)

    def test_max_50_entries(self):
        users = []
        for i in range(55):
            u = User.objects.create_user(username=f'user{i}', password='pass')
            LeaderboardEntry.objects.create(user=u, total_points=100 - i, rank=i + 1)
            users.append(u)

        resp = self.client.get('/achievements/leaderboard/')
        self.assertEqual(len(resp.context['entries']), 50)
