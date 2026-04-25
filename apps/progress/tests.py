import json

from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse

from apps.core.models import Category, Module
from apps.progress.models import ActivityLog, UserProgress


class ProgressTestBase(TestCase):
    """Shared setup for progress tests."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='learner', password='testpass123'
        )
        self.client = Client()
        self.client.login(username='learner', password='testpass123')

        self.category = Category.objects.create(
            name='Models', slug='models', icon='database',
            description='Model category', order=1,
        )
        self.module1 = Module.objects.create(
            title='Intro to Models', slug='intro-models',
            description='Learn models', category=self.category,
            difficulty='beginner', estimated_time=30, order=1,
        )
        self.module2 = Module.objects.create(
            title='Advanced Models', slug='advanced-models',
            description='Advanced model topics', category=self.category,
            difficulty='intermediate', estimated_time=45, order=2,
        )


class ProgressOverviewViewTests(ProgressTestBase):
    """Tests for GET /progress/ endpoint."""

    def test_overview_html_response(self):
        """Default request returns HTML (TemplateView)."""
        resp = self.client.get(reverse('progress:overview'))
        self.assertEqual(resp.status_code, 200)
        # Should use the template (even if it doesn't exist yet, status is 200
        # because TemplateView will raise TemplateDoesNotExist — we catch that below)

    def test_overview_json_via_query_param(self):
        """?format=json returns JSON with progress stats."""
        resp = self.client.get(
            reverse('progress:overview'), {'format': 'json'}
        )
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.content)
        self.assertEqual(data['total_modules'], 2)
        self.assertEqual(data['completed'], 0)
        self.assertEqual(data['in_progress'], 0)
        self.assertEqual(data['completion_percentage'], 0)
        self.assertEqual(data['total_time_minutes'], 0)
        self.assertIn('recent_activity', data)

    def test_overview_json_via_accept_header(self):
        """Accept: application/json returns JSON."""
        resp = self.client.get(
            reverse('progress:overview'),
            HTTP_ACCEPT='application/json',
        )
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.content)
        self.assertIn('total_modules', data)

    def test_overview_with_progress(self):
        """Stats reflect actual user progress."""
        UserProgress.objects.create(
            user=self.user, module=self.module1, status='completed',
        )
        UserProgress.objects.create(
            user=self.user, module=self.module2, status='in_progress',
        )
        resp = self.client.get(
            reverse('progress:overview'), {'format': 'json'}
        )
        data = json.loads(resp.content)
        self.assertEqual(data['completed'], 1)
        self.assertEqual(data['in_progress'], 1)
        self.assertEqual(data['completion_percentage'], 50.0)

    def test_overview_requires_login(self):
        """Unauthenticated users are redirected."""
        self.client.logout()
        resp = self.client.get(reverse('progress:overview'))
        self.assertEqual(resp.status_code, 302)


class StartModuleViewTests(ProgressTestBase):
    """Tests for POST /progress/start/<slug>/."""

    def test_start_module_creates_progress(self):
        resp = self.client.post(
            reverse('progress:start_module', args=['intro-models'])
        )
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.content)
        self.assertTrue(data['success'])
        self.assertEqual(data['status'], 'in_progress')

        progress = UserProgress.objects.get(
            user=self.user, module=self.module1
        )
        self.assertEqual(progress.status, 'in_progress')
        self.assertIsNotNone(progress.started_at)

    def test_start_module_idempotent(self):
        """Starting an already in-progress module doesn't break."""
        UserProgress.objects.create(
            user=self.user, module=self.module1, status='in_progress',
        )
        resp = self.client.post(
            reverse('progress:start_module', args=['intro-models'])
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(UserProgress.objects.filter(
            user=self.user, module=self.module1
        ).count(), 1)

    def test_start_module_requires_post(self):
        resp = self.client.get(
            reverse('progress:start_module', args=['intro-models'])
        )
        self.assertEqual(resp.status_code, 405)

    def test_start_module_requires_login(self):
        self.client.logout()
        resp = self.client.post(
            reverse('progress:start_module', args=['intro-models'])
        )
        self.assertEqual(resp.status_code, 302)

    def test_start_nonexistent_module_404(self):
        resp = self.client.post(
            reverse('progress:start_module', args=['no-such-module'])
        )
        self.assertEqual(resp.status_code, 404)


class CompleteModuleViewTests(ProgressTestBase):
    """Tests for POST /progress/complete/<slug>/."""

    def test_complete_module(self):
        UserProgress.objects.create(
            user=self.user, module=self.module1, status='in_progress',
        )
        resp = self.client.post(
            reverse('progress:complete_module', args=['intro-models'])
        )
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.content)
        self.assertTrue(data['success'])
        self.assertEqual(data['status'], 'completed')

        progress = UserProgress.objects.get(
            user=self.user, module=self.module1
        )
        self.assertEqual(progress.status, 'completed')

    def test_complete_module_creates_if_missing(self):
        """Completing a module that has no progress record creates one."""
        resp = self.client.post(
            reverse('progress:complete_module', args=['intro-models'])
        )
        self.assertEqual(resp.status_code, 200)
        progress = UserProgress.objects.get(
            user=self.user, module=self.module1
        )
        self.assertEqual(progress.status, 'completed')
        self.assertIsNotNone(progress.completed_at)

    def test_complete_already_completed_idempotent(self):
        """Completing an already-completed module is a no-op."""
        UserProgress.objects.create(
            user=self.user, module=self.module1, status='completed',
        )
        resp = self.client.post(
            reverse('progress:complete_module', args=['intro-models'])
        )
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.content)
        self.assertTrue(data['success'])

    def test_complete_module_requires_post(self):
        resp = self.client.get(
            reverse('progress:complete_module', args=['intro-models'])
        )
        self.assertEqual(resp.status_code, 405)

    def test_complete_module_requires_login(self):
        self.client.logout()
        resp = self.client.post(
            reverse('progress:complete_module', args=['intro-models'])
        )
        self.assertEqual(resp.status_code, 302)


class ActivityHistoryViewTests(ProgressTestBase):
    """Tests for GET /progress/history/."""

    def test_history_json_via_query_param(self):
        resp = self.client.get(
            reverse('progress:history'), {'format': 'json'}
        )
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.content)
        self.assertIn('activities', data)
        self.assertIsInstance(data['activities'], list)

    def test_history_json_via_accept_header(self):
        resp = self.client.get(
            reverse('progress:history'),
            HTTP_ACCEPT='application/json',
        )
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.content)
        self.assertIn('activities', data)

    def test_history_contains_activity(self):
        """Activity log entries appear in history."""
        ActivityLog.objects.create(
            user=self.user, activity_type='module_started',
            module=self.module1, details={'status': 'in_progress'},
        )
        resp = self.client.get(
            reverse('progress:history'), {'format': 'json'}
        )
        data = json.loads(resp.content)
        self.assertEqual(len(data['activities']), 1)
        self.assertEqual(data['activities'][0]['type'], 'module_started')
        self.assertEqual(data['activities'][0]['module'], 'Intro to Models')

    def test_history_requires_login(self):
        self.client.logout()
        resp = self.client.get(reverse('progress:history'))
        self.assertEqual(resp.status_code, 302)
