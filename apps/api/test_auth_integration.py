"""Integration tests for authentication and authorization flows.

Verifies that public endpoints are accessible without login, protected
endpoints require authentication, session auth works end-to-end, user
data is properly isolated, and custom permission/authentication classes
behave correctly.
"""

from django.contrib.auth.models import User
from django.test import TestCase, RequestFactory

from apps.achievements.models import Badge, UserBadge
from apps.api.authentication import CsrfExemptSessionAuthentication
from apps.api.permissions import IsOwnerOrReadOnly
from apps.core.models import Category, Module
from apps.progress.models import ActivityLog, UserProgress


class _TestDataMixin:
    """Shared helper to create common test fixtures."""

    @classmethod
    def _create_module(cls, slug="test-module", title="Test Module"):
        cat, _ = Category.objects.get_or_create(
            slug="testing",
            defaults={
                "name": "Testing",
                "icon": "icon-test",
                "description": "Test category",
                "order": 1,
            },
        )
        return Module.objects.create(
            title=title,
            slug=slug,
            description="A test module",
            category=cat,
            difficulty="beginner",
            order=1,
            estimated_time=10,
            is_published=True,
        )


# ── 1. Public endpoints accessible without auth ─────────────────────


class PublicEndpointTests(_TestDataMixin, TestCase):
    """Public pages and API endpoints must return 200 without login."""

    @classmethod
    def setUpTestData(cls):
        cls.module = cls._create_module()

    def test_home_page(self):
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)

    def test_module_detail(self):
        resp = self.client.get(f"/modules/{self.module.slug}/")
        self.assertEqual(resp.status_code, 200)

    def test_leaderboard_page(self):
        resp = self.client.get("/achievements/leaderboard/")
        self.assertEqual(resp.status_code, 200)

    def test_api_module_list(self):
        resp = self.client.get("/api/v1/modules/")
        self.assertEqual(resp.status_code, 200)

    def test_api_module_detail(self):
        resp = self.client.get(f"/api/v1/modules/{self.module.slug}/")
        self.assertEqual(resp.status_code, 200)

    def test_api_badge_list(self):
        resp = self.client.get("/api/v1/badges/")
        self.assertEqual(resp.status_code, 200)

    def test_api_leaderboard(self):
        resp = self.client.get("/api/v1/leaderboard/")
        self.assertEqual(resp.status_code, 200)

    def test_api_search(self):
        resp = self.client.get("/api/v1/search/?q=test")
        self.assertEqual(resp.status_code, 200)

    def test_code_execution_endpoint(self):
        """POST to execute endpoint should return 200 (or 400) — not 302/403."""
        resp = self.client.post(
            "/api/v1/execute/",
            data='{"code": "print(1)"}',
            content_type="application/json",
        )
        self.assertIn(resp.status_code, (200, 400))


# ── 2. Protected endpoints require auth ──────────────────────────────


class ProtectedEndpointTests(_TestDataMixin, TestCase):
    """Protected pages/endpoints must redirect or deny unauthenticated users."""

    @classmethod
    def setUpTestData(cls):
        cls.module = cls._create_module()

    def test_progress_overview_redirects(self):
        resp = self.client.get("/progress/")
        self.assertEqual(resp.status_code, 302)

    def test_start_module_redirects(self):
        resp = self.client.post(f"/progress/start/{self.module.slug}/")
        self.assertEqual(resp.status_code, 302)

    def test_complete_module_redirects(self):
        resp = self.client.post(f"/progress/complete/{self.module.slug}/")
        self.assertEqual(resp.status_code, 302)

    def test_activity_history_redirects(self):
        resp = self.client.get("/progress/history/")
        self.assertEqual(resp.status_code, 302)

    def test_achievements_page_redirects(self):
        resp = self.client.get("/achievements/")
        self.assertEqual(resp.status_code, 302)

    def test_check_badges_redirects(self):
        resp = self.client.get("/achievements/check/")
        self.assertEqual(resp.status_code, 302)

    def test_api_progress_viewset_denied(self):
        resp = self.client.get("/api/v1/progress/")
        self.assertIn(resp.status_code, (401, 403))

    def test_api_user_badges_viewset_denied(self):
        resp = self.client.get("/api/v1/user-badges/")
        self.assertIn(resp.status_code, (401, 403))

    def test_api_activity_viewset_denied(self):
        resp = self.client.get("/api/v1/activity/")
        self.assertIn(resp.status_code, (401, 403))


# ── 3. Session authentication flow ──────────────────────────────────


class SessionAuthFlowTests(_TestDataMixin, TestCase):
    """Login → access protected resource → logout → verify denied."""

    @classmethod
    def setUpTestData(cls):
        cls.module = cls._create_module()
        cls.user = User.objects.create_user(
            username="sessionuser", password="testpass123"
        )

    def test_full_session_lifecycle(self):
        # 1. Login
        logged_in = self.client.login(username="sessionuser", password="testpass123")
        self.assertTrue(logged_in)

        # 2. Access protected endpoint — should succeed
        resp = self.client.get("/progress/")
        self.assertEqual(resp.status_code, 200)

        # 3. Logout
        self.client.logout()

        # 4. Same endpoint should now redirect
        resp = self.client.get("/progress/")
        self.assertEqual(resp.status_code, 302)

    def test_session_auth_api_progress(self):
        """API viewset should work after login and fail after logout."""
        self.client.login(username="sessionuser", password="testpass123")
        resp = self.client.get("/api/v1/progress/")
        self.assertEqual(resp.status_code, 200)

        self.client.logout()
        resp = self.client.get("/api/v1/progress/")
        self.assertIn(resp.status_code, (401, 403))


# ── 4. User data isolation ───────────────────────────────────────────


class UserDataIsolationTests(_TestDataMixin, TestCase):
    """User A's progress/badges/activity must not be visible to User B."""

    @classmethod
    def setUpTestData(cls):
        cls.module = cls._create_module()
        cls.user_a = User.objects.create_user(
            username="user_a", password="pass_a"
        )
        cls.user_b = User.objects.create_user(
            username="user_b", password="pass_b"
        )

        # Create progress for user_a
        cls.progress_a = UserProgress.objects.create(
            user=cls.user_a, module=cls.module, status="in_progress"
        )

        # Create a badge and award it to user_a
        cls.badge = Badge.objects.create(
            name="Test Badge",
            slug="test-badge",
            description="A test badge",
            icon="icon-star",
            badge_type="special",
            criteria={"code_executions": 999},
            points=10,
        )
        cls.user_badge_a = UserBadge.objects.create(
            user=cls.user_a, badge=cls.badge
        )

        # Create activity for user_a
        cls.activity_a = ActivityLog.objects.create(
            user=cls.user_a,
            activity_type="module_started",
            module=cls.module,
        )

    def test_user_b_cannot_see_user_a_progress(self):
        self.client.login(username="user_b", password="pass_b")
        resp = self.client.get("/api/v1/progress/")
        self.assertEqual(resp.status_code, 200)
        results = resp.json().get("results", resp.json())
        # user_b has no progress — the list should be empty
        if isinstance(results, list):
            self.assertEqual(len(results), 0)
        else:
            self.assertEqual(results.get("count", 0), 0)

    def test_user_b_cannot_see_user_a_badges(self):
        self.client.login(username="user_b", password="pass_b")
        resp = self.client.get("/api/v1/user-badges/")
        self.assertEqual(resp.status_code, 200)
        results = resp.json().get("results", resp.json())
        if isinstance(results, list):
            self.assertEqual(len(results), 0)
        else:
            self.assertEqual(results.get("count", 0), 0)

    def test_user_b_cannot_see_user_a_activity(self):
        self.client.login(username="user_b", password="pass_b")
        resp = self.client.get("/api/v1/activity/")
        self.assertEqual(resp.status_code, 200)
        results = resp.json().get("results", resp.json())
        if isinstance(results, list):
            self.assertEqual(len(results), 0)
        else:
            self.assertEqual(results.get("count", 0), 0)

    def test_user_a_sees_own_progress(self):
        self.client.login(username="user_a", password="pass_a")
        resp = self.client.get("/api/v1/progress/")
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        results = data.get("results", data)
        if isinstance(results, list):
            self.assertGreaterEqual(len(results), 1)
        else:
            self.assertGreaterEqual(data.get("count", 0), 1)


# ── 5. IsOwnerOrReadOnly permission ─────────────────────────────────


class IsOwnerOrReadOnlyTests(TestCase):
    """Test the custom IsOwnerOrReadOnly permission class directly."""

    def setUp(self):
        self.permission = IsOwnerOrReadOnly()
        self.factory = RequestFactory()
        self.owner = User.objects.create_user(username="owner", password="pass")
        self.other = User.objects.create_user(username="other", password="pass")

    def _make_obj(self, user):
        """Return a simple object with a ``user`` attribute."""

        class _FakeObj:
            pass

        obj = _FakeObj()
        obj.user = user
        return obj

    def test_safe_methods_allowed_for_anyone(self):
        for method in ("GET", "HEAD", "OPTIONS"):
            request = self.factory.generic(method, "/fake/")
            request.user = self.other
            self.assertTrue(
                self.permission.has_object_permission(
                    request, None, self._make_obj(self.owner)
                )
            )

    def test_write_allowed_for_owner(self):
        for method in ("POST", "PUT", "PATCH", "DELETE"):
            request = self.factory.generic(method, "/fake/")
            request.user = self.owner
            self.assertTrue(
                self.permission.has_object_permission(
                    request, None, self._make_obj(self.owner)
                )
            )

    def test_write_denied_for_non_owner(self):
        for method in ("POST", "PUT", "PATCH", "DELETE"):
            request = self.factory.generic(method, "/fake/")
            request.user = self.other
            self.assertFalse(
                self.permission.has_object_permission(
                    request, None, self._make_obj(self.owner)
                )
            )


# ── 6. CsrfExemptSessionAuthentication ──────────────────────────────


class CsrfExemptSessionAuthenticationTests(TestCase):
    """The custom auth class must skip CSRF enforcement."""

    def test_enforce_csrf_returns_none(self):
        """enforce_csrf should be a no-op (return None)."""
        auth = CsrfExemptSessionAuthentication()
        factory = RequestFactory()
        request = factory.post("/fake/")
        # Should not raise — standard SessionAuthentication would raise here
        result = auth.enforce_csrf(request)
        self.assertIsNone(result)

    def test_inherits_session_authentication(self):
        from rest_framework.authentication import SessionAuthentication

        self.assertTrue(
            issubclass(CsrfExemptSessionAuthentication, SessionAuthentication)
        )
