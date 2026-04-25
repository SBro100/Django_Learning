"""Tests for modules views (ModuleDetailView and mark_module_complete)."""

from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse

from apps.achievements.models import Badge, UserBadge
from apps.core.models import Category, Module, ModuleContent
from apps.progress.models import UserProgress


class ModuleViewTestBase(TestCase):
    """Shared setup for module view tests."""

    @classmethod
    def setUpTestData(cls):
        cls.category = Category.objects.create(
            name='Models', slug='models', icon='database',
            description='Model category', order=1,
        )
        cls.module1 = Module.objects.create(
            title='Intro to Models', slug='intro-models',
            description='Learn models', category=cls.category,
            difficulty='beginner', estimated_time=30, order=1,
            is_published=True,
        )
        cls.module2 = Module.objects.create(
            title='Advanced Models', slug='advanced-models',
            description='Advanced model topics', category=cls.category,
            difficulty='beginner', estimated_time=45, order=2,
            is_published=True,
        )
        cls.unpublished = Module.objects.create(
            title='Draft Module', slug='draft-module',
            description='Not published', category=cls.category,
            difficulty='beginner', estimated_time=10, order=99,
            is_published=False,
        )
        # Add content to module1
        ModuleContent.objects.create(
            module=cls.module1, title='Section 1',
            content_type='explanation', content='Intro text', order=1,
        )
        ModuleContent.objects.create(
            module=cls.module1, title='Section 2',
            content_type='code_example', content='Code text',
            code_snippet='print("hello")', order=2,
        )
        # Add a prerequisite
        cls.module2.prerequisites.add(cls.module1)

    def setUp(self):
        self.user = User.objects.create_user(
            username='learner', password='testpass123',
        )
        self.client = Client()


class ModuleDetailViewTests(ModuleViewTestBase):
    """Tests for GET /modules/<slug>/."""

    def test_loads_published_module(self):
        resp = self.client.get(reverse('modules:detail', args=['intro-models']))
        self.assertEqual(resp.status_code, 200)
        self.assertTemplateUsed(resp, 'modules/detail.html')
        self.assertEqual(resp.context['module'].slug, 'intro-models')

    def test_404_for_unpublished_module(self):
        resp = self.client.get(reverse('modules:detail', args=['draft-module']))
        self.assertEqual(resp.status_code, 404)

    def test_context_has_contents(self):
        resp = self.client.get(reverse('modules:detail', args=['intro-models']))
        contents = list(resp.context['contents'])
        self.assertEqual(len(contents), 2)
        self.assertEqual(contents[0].title, 'Section 1')
        self.assertEqual(contents[1].title, 'Section 2')

    def test_context_has_prerequisites(self):
        resp = self.client.get(reverse('modules:detail', args=['advanced-models']))
        prereqs = list(resp.context['prerequisites'])
        self.assertEqual(len(prereqs), 1)
        self.assertEqual(prereqs[0].slug, 'intro-models')

    def test_next_prev_navigation(self):
        resp = self.client.get(reverse('modules:detail', args=['intro-models']))
        self.assertIsNone(resp.context['previous_module'])
        self.assertEqual(resp.context['next_module'].slug, 'advanced-models')

        resp2 = self.client.get(reverse('modules:detail', args=['advanced-models']))
        self.assertEqual(resp2.context['previous_module'].slug, 'intro-models')

    def test_authenticated_user_gets_progress(self):
        self.client.login(username='learner', password='testpass123')
        resp = self.client.get(reverse('modules:detail', args=['intro-models']))
        self.assertIn('user_progress', resp.context)
        progress = resp.context['user_progress']
        self.assertEqual(progress.status, 'in_progress')
        self.assertEqual(progress.user, self.user)

    def test_auto_creates_in_progress_for_authenticated(self):
        self.client.login(username='learner', password='testpass123')
        self.assertFalse(
            UserProgress.objects.filter(user=self.user, module=self.module1).exists()
        )
        self.client.get(reverse('modules:detail', args=['intro-models']))
        progress = UserProgress.objects.get(user=self.user, module=self.module1)
        self.assertEqual(progress.status, 'in_progress')

    def test_anonymous_user_no_progress_context(self):
        resp = self.client.get(reverse('modules:detail', args=['intro-models']))
        self.assertNotIn('user_progress', resp.context)
        self.assertEqual(UserProgress.objects.count(), 0)


class MarkModuleCompleteTests(ModuleViewTestBase):
    """Tests for POST /modules/<slug>/complete/."""

    def setUp(self):
        super().setUp()
        self.client.login(username='learner', password='testpass123')
        self.url = reverse('modules:complete', args=['intro-models'])

    def test_marks_module_completed(self):
        UserProgress.objects.create(
            user=self.user, module=self.module1, status='in_progress',
        )
        resp = self.client.post(
            self.url,
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        self.assertEqual(resp.status_code, 200)
        progress = UserProgress.objects.get(user=self.user, module=self.module1)
        self.assertEqual(progress.status, 'completed')
        self.assertIsNotNone(progress.completed_at)

    def test_returns_json_for_ajax(self):
        resp = self.client.post(
            self.url,
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertTrue(data['success'])
        self.assertEqual(data['status'], 'completed')
        self.assertIn('message', data)

    def test_returns_json_for_accept_header(self):
        resp = self.client.post(
            self.url,
            HTTP_ACCEPT='application/json',
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertTrue(data['success'])

    def test_redirects_for_non_ajax(self):
        resp = self.client.post(self.url)
        self.assertEqual(resp.status_code, 302)
        self.assertRedirects(
            resp,
            reverse('modules:detail', args=['intro-models']),
        )

    def test_requires_login(self):
        self.client.logout()
        resp = self.client.post(self.url)
        self.assertEqual(resp.status_code, 302)
        self.assertIn('login', resp.url)

    def test_requires_post(self):
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 405)

    def test_404_for_unpublished(self):
        url = reverse('modules:complete', args=['draft-module'])
        resp = self.client.post(url)
        self.assertEqual(resp.status_code, 404)

    def test_awards_badges_on_completion(self):
        badge = Badge.objects.create(
            name='First Steps', slug='first-steps',
            description='Complete your first module',
            icon='🎯', badge_type='module_completion',
            criteria={'modules_completed': 1}, points=10,
        )
        resp = self.client.post(
            self.url,
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        # Badge should have been awarded
        self.assertTrue(
            UserBadge.objects.filter(user=self.user, badge=badge).exists()
        )
