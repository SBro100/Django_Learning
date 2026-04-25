"""
End-to-end tests simulating complete learner journeys through the application.

These tests exercise the full stack using Django's test Client — models, views,
URLs, signals, badge logic, leaderboard updates, and the REST API.
"""

import json

from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.urls import reverse

from apps.achievements.models import Badge, LeaderboardEntry, UserBadge
from apps.core.models import Category, Module, ModuleContent
from apps.progress.models import ActivityLog, UserProgress


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------

class _E2ETestMixin:
    """Shared data-creation helpers for all e2e test classes."""

    def _create_category(self, name="Models", slug="models", **kwargs):
        defaults = {
            "icon": "fa-database",
            "description": f"Learn about {name}",
            "order": 0,
        }
        defaults.update(kwargs)
        return Category.objects.create(name=name, slug=slug, **defaults)

    def _create_module(self, category, title, slug, difficulty="beginner",
                       order=0, estimated_time=30, **kwargs):
        defaults = {"is_published": True}
        defaults.update(kwargs)
        return Module.objects.create(
            title=title,
            slug=slug,
            description=f"Learn about {title}",
            category=category,
            difficulty=difficulty,
            order=order,
            estimated_time=estimated_time,
            **defaults,
        )

    def _add_content(self, module, title="Intro", content_type="explanation",
                     content="Some content", order=0, **kwargs):
        return ModuleContent.objects.create(
            module=module,
            title=title,
            content_type=content_type,
            content=content,
            order=order,
            **kwargs,
        )

    def _create_badge(self, name, slug, badge_type, criteria, points=10, **kw):
        return Badge.objects.create(
            name=name,
            slug=slug,
            description=f"Badge: {name}",
            icon="fa-trophy",
            badge_type=badge_type,
            criteria=criteria,
            points=points,
            **kw,
        )

    def _create_user(self, username="learner", password="testpass123"):
        return User.objects.create_user(username=username, password=password)

    def _login(self, username="learner", password="testpass123"):
        self.client.login(username=username, password=password)


# ---------------------------------------------------------------------------
# 1. New learner discovery flow (anonymous)
# ---------------------------------------------------------------------------

class TestNewLearnerDiscoveryFlow(TestCase, _E2ETestMixin):
    """
    Anonymous user visits home → browses by difficulty → searches for a topic
    → views module detail → sees content sections.
    """

    def setUp(self):
        self.cat_models = self._create_category("Models", "models")
        self.cat_views = self._create_category("Views", "views", order=1)

        self.mod_beginner = self._create_module(
            self.cat_models, "Django Models", "django-models",
            difficulty="beginner", order=1,
        )
        self._add_content(self.mod_beginner, "What are models?",
                          content="Models map to DB tables.")
        self._add_content(self.mod_beginner, "Field types",
                          content_type="code_example",
                          content="CharField, IntegerField …", order=1)

        self.mod_intermediate = self._create_module(
            self.cat_views, "Class-Based Views", "class-based-views",
            difficulty="intermediate", order=1,
        )
        self._add_content(self.mod_intermediate, "CBV overview",
                          content="Generic views explained.")


    # -- Step 1: Visit home page -----------------------------------------
    def test_home_page_loads_with_modules(self):
        resp = self.client.get(reverse("core:home"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Django Models")
        self.assertContains(resp, "Class-Based Views")

    # -- Step 2: Browse by difficulty ------------------------------------
    def test_filter_by_beginner_difficulty(self):
        resp = self.client.get(reverse("core:home"), {"difficulty": "beginner"})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Django Models")
        self.assertNotContains(resp, "Class-Based Views")

    def test_filter_by_intermediate_difficulty(self):
        resp = self.client.get(reverse("core:home"), {"difficulty": "intermediate"})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Class-Based Views")
        self.assertNotContains(resp, "Django Models")

    # -- Step 3: Search for a topic --------------------------------------
    def test_search_for_models(self):
        resp = self.client.get(reverse("core:home"), {"q": "models"})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Django Models")

    # -- Step 4: View module detail --------------------------------------
    def test_module_detail_page_loads(self):
        resp = self.client.get(
            reverse("modules:detail", kwargs={"slug": "django-models"})
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Django Models")

    # -- Step 5: Content sections present --------------------------------
    def test_module_detail_shows_content_sections(self):
        resp = self.client.get(
            reverse("modules:detail", kwargs={"slug": "django-models"})
        )
        self.assertContains(resp, "What are models?")
        self.assertContains(resp, "Field types")

    # -- Full journey in one test ----------------------------------------
    def test_full_anonymous_discovery_journey(self):
        """Walk through the entire anonymous discovery flow end-to-end."""
        # Home
        resp = self.client.get(reverse("core:home"))
        self.assertEqual(resp.status_code, 200)

        # Filter beginner
        resp = self.client.get(reverse("core:home"), {"difficulty": "beginner"})
        self.assertContains(resp, "Django Models")

        # Search
        resp = self.client.get(reverse("core:home"), {"q": "models"})
        self.assertContains(resp, "Django Models")

        # Detail
        resp = self.client.get(
            reverse("modules:detail", kwargs={"slug": "django-models"})
        )
        self.assertContains(resp, "What are models?")
        self.assertContains(resp, "Field types")


# ---------------------------------------------------------------------------
# 2. Learner registration and first module
# ---------------------------------------------------------------------------

class TestLearnerRegistrationAndFirstModule(TestCase, _E2ETestMixin):
    """
    Create user → login → visit home → click into beginner module →
    progress auto-created → execute code in sandbox → complete module →
    verify progress updated, badge earned, leaderboard entry created.
    """

    def setUp(self):
        self.cat = self._create_category()
        self.mod = self._create_module(
            self.cat, "Django Models", "django-models",
            difficulty="beginner",
        )
        self._add_content(self.mod, "Intro", content="Intro content")

        # Badge awarded after completing 1 module
        self.badge = self._create_badge(
            "First Steps", "first-steps",
            badge_type="module_completion",
            criteria={"modules_completed": 1},
            points=10,
        )

        self.user = self._create_user()

    def test_full_first_module_journey(self):
        # 1. Login
        self._login()

        # 2. Home page
        resp = self.client.get(reverse("core:home"))
        self.assertEqual(resp.status_code, 200)

        # 3. Visit module detail — progress auto-created as in_progress
        resp = self.client.get(
            reverse("modules:detail", kwargs={"slug": "django-models"})
        )
        self.assertEqual(resp.status_code, 200)
        progress = UserProgress.objects.get(user=self.user, module=self.mod)
        self.assertEqual(progress.status, "in_progress")

        # 4. Execute code in sandbox
        resp = self.client.post(
            reverse("api:execute_code"),
            data=json.dumps({"code": "print('hello')"}),
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertTrue(data["success"])

        # 5. Complete module via the modules app endpoint (AJAX style)
        resp = self.client.post(
            reverse("modules:complete", kwargs={"slug": "django-models"}),
            HTTP_ACCEPT="application/json",
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertTrue(data["success"])
        self.assertEqual(data["status"], "completed")

        # 6. Verify progress updated
        progress.refresh_from_db()
        self.assertEqual(progress.status, "completed")
        self.assertIsNotNone(progress.completed_at)

        # 7. Verify badge earned
        self.assertTrue(
            UserBadge.objects.filter(
                user=self.user, badge=self.badge
            ).exists()
        )

        # 8. Verify leaderboard entry created (signal-driven)
        entry = LeaderboardEntry.objects.get(user=self.user)
        self.assertEqual(entry.modules_completed, 1)
        self.assertGreaterEqual(entry.total_points, 10)


# ---------------------------------------------------------------------------
# 3. Multi-module learning path
# ---------------------------------------------------------------------------

class TestMultiModuleLearningPath(TestCase, _E2ETestMixin):
    """
    Authenticated user completes beginner module → moves to intermediate →
    completes it → checks progress overview → verifies stats → checks
    achievements page → verifies badges displayed.
    """

    def setUp(self):
        self.cat = self._create_category()

        self.mod_beg = self._create_module(
            self.cat, "Beginner Module", "beginner-mod",
            difficulty="beginner", order=1,
        )
        self._add_content(self.mod_beg, "Beginner content")

        self.mod_int = self._create_module(
            self.cat, "Intermediate Module", "intermediate-mod",
            difficulty="intermediate", order=1,
        )
        self._add_content(self.mod_int, "Intermediate content")

        # Badges
        self.badge_first = self._create_badge(
            "First Steps", "first-steps",
            badge_type="module_completion",
            criteria={"modules_completed": 1},
            points=10,
        )

        self.user = self._create_user()

    def test_multi_module_path(self):
        self._login()

        # -- Complete beginner module ------------------------------------
        self.client.get(
            reverse("modules:detail", kwargs={"slug": "beginner-mod"})
        )
        self.client.post(
            reverse("modules:complete", kwargs={"slug": "beginner-mod"}),
            HTTP_ACCEPT="application/json",
        )

        # -- Complete intermediate module --------------------------------
        self.client.get(
            reverse("modules:detail", kwargs={"slug": "intermediate-mod"})
        )
        self.client.post(
            reverse("modules:complete", kwargs={"slug": "intermediate-mod"}),
            HTTP_ACCEPT="application/json",
        )

        # -- Check progress overview (JSON) ------------------------------
        resp = self.client.get(
            reverse("progress:overview"),
            HTTP_ACCEPT="application/json",
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data["completed"], 2)
        # 2 published modules → 100 %
        self.assertEqual(data["completion_percentage"], 100.0)

        # -- Check achievements page -------------------------------------
        resp = self.client.get(reverse("achievements:achievements"))
        self.assertEqual(resp.status_code, 200)
        # Badge should be displayed
        self.assertContains(resp, "First Steps")

        # -- Verify badge earned -----------------------------------------
        self.assertTrue(
            UserBadge.objects.filter(
                user=self.user, badge=self.badge_first
            ).exists()
        )

        # -- Verify leaderboard entry ------------------------------------
        entry = LeaderboardEntry.objects.get(user=self.user)
        self.assertEqual(entry.modules_completed, 2)


# ---------------------------------------------------------------------------
# 4. Search and filter journey
# ---------------------------------------------------------------------------

class TestSearchAndFilterJourney(TestCase, _E2ETestMixin):
    """
    User searches for "models" → filters by beginner → filters by category →
    verifies results at each step → clears filters → sees all modules.
    """

    def setUp(self):
        self.cat_models = self._create_category("Models", "models")
        self.cat_views = self._create_category("Views", "views", order=1)

        self.mod1 = self._create_module(
            self.cat_models, "Django Models Intro", "django-models-intro",
            difficulty="beginner", order=1,
        )
        self.mod2 = self._create_module(
            self.cat_models, "Advanced Models", "advanced-models",
            difficulty="advanced", order=2,
        )
        self.mod3 = self._create_module(
            self.cat_views, "Views Basics", "views-basics",
            difficulty="beginner", order=1,
        )

    def test_search_and_filter_journey(self):
        # 1. Search for "models"
        resp = self.client.get(reverse("core:home"), {"q": "models"})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Django Models Intro")
        self.assertContains(resp, "Advanced Models")
        self.assertNotContains(resp, "Views Basics")

        # 2. Filter by beginner
        resp = self.client.get(reverse("core:home"), {"difficulty": "beginner"})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Django Models Intro")
        self.assertContains(resp, "Views Basics")
        self.assertNotContains(resp, "Advanced Models")

        # 3. Filter by category
        resp = self.client.get(reverse("core:home"), {"category": "models"})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Django Models Intro")
        self.assertContains(resp, "Advanced Models")
        self.assertNotContains(resp, "Views Basics")

        # 4. Combined: beginner + models category
        resp = self.client.get(
            reverse("core:home"),
            {"difficulty": "beginner", "category": "models"},
        )
        self.assertContains(resp, "Django Models Intro")
        self.assertNotContains(resp, "Advanced Models")
        self.assertNotContains(resp, "Views Basics")

        # 5. Clear filters — see all modules
        resp = self.client.get(reverse("core:home"))
        self.assertContains(resp, "Django Models Intro")
        self.assertContains(resp, "Advanced Models")
        self.assertContains(resp, "Views Basics")


# ---------------------------------------------------------------------------
# 5. API-driven learning flow
# ---------------------------------------------------------------------------

class TestAPIDrivenLearningFlow(TestCase, _E2ETestMixin):
    """
    Use the REST API endpoints to: list modules → get module detail →
    start progress → complete progress → check summary → verify badges
    via API → check leaderboard via API.
    """

    def setUp(self):
        self.cat = self._create_category()
        self.mod = self._create_module(
            self.cat, "API Module", "api-module",
            difficulty="beginner",
        )
        self._add_content(self.mod, "API content")

        self.badge = self._create_badge(
            "First Steps", "first-steps",
            badge_type="module_completion",
            criteria={"modules_completed": 1},
            points=10,
        )

        self.user = self._create_user()

    def test_full_api_learning_flow(self):
        self._login()

        # 1. List modules via API
        resp = self.client.get("/api/v1/modules/")
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        # DRF returns paginated or list — handle both
        results = data.get("results", data)
        self.assertTrue(len(results) >= 1)
        slugs = [m["slug"] for m in results]
        self.assertIn("api-module", slugs)

        # 2. Get module detail via API
        resp = self.client.get("/api/v1/modules/api-module/")
        self.assertEqual(resp.status_code, 200)
        detail = resp.json()
        self.assertEqual(detail["title"], "API Module")
        self.assertIn("contents", detail)

        # 3. Start progress via API (create progress entry)
        resp = self.client.post(
            "/api/v1/progress/",
            data=json.dumps({"module": "api-module", "status": "in_progress"}),
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 201)
        progress_id = resp.json()["id"]

        # 4. Complete progress via API (update)
        resp = self.client.patch(
            f"/api/v1/progress/{progress_id}/",
            data=json.dumps({"status": "completed"}),
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()["status"], "completed")

        # 5. Check progress summary via API
        resp = self.client.get("/api/v1/progress/summary/")
        self.assertEqual(resp.status_code, 200)
        summary = resp.json()
        self.assertEqual(summary["completed"], 1)
        self.assertGreater(summary["completion_percentage"], 0)

        # 6. Verify badges via API
        resp = self.client.get("/api/v1/user-badges/")
        self.assertEqual(resp.status_code, 200)
        badges_data = resp.json()
        badge_results = badges_data.get("results", badges_data)
        badge_names = [b["badge"]["name"] for b in badge_results]
        self.assertIn("First Steps", badge_names)

        # 7. Check leaderboard via API
        resp = self.client.get("/api/v1/leaderboard/")
        self.assertEqual(resp.status_code, 200)
        lb_data = resp.json()
        lb_results = lb_data.get("results", lb_data)
        usernames = [e["username"] for e in lb_results]
        self.assertIn("learner", usernames)
