"""
End-to-end tests for module completion scenarios.

These tests exercise the full completion flow — models, views, signals,
badge logic, leaderboard updates, and progress tracking — using Django's
test Client.
"""

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from apps.achievements.models import Badge, LeaderboardEntry, UserBadge
from apps.core.models import Category, Module
from apps.progress.models import ActivityLog, UserProgress


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------

class _CompletionTestMixin:
    """Data-creation helpers shared across all completion test classes."""

    def _create_category(self, name="General", slug="general", **kwargs):
        defaults = {"icon": "fa-book", "description": f"{name} category", "order": 0}
        defaults.update(kwargs)
        return Category.objects.create(name=name, slug=slug, **defaults)

    def _create_module(self, category, title, slug, difficulty="beginner",
                       order=0, estimated_time=20, **kwargs):
        defaults = {"is_published": True}
        defaults.update(kwargs)
        return Module.objects.create(
            title=title, slug=slug,
            description=f"About {title}",
            category=category, difficulty=difficulty,
            order=order, estimated_time=estimated_time,
            **defaults,
        )

    def _create_badge(self, name, slug, badge_type, criteria, points=10, **kw):
        return Badge.objects.create(
            name=name, slug=slug,
            description=f"Badge: {name}",
            icon="fa-trophy", badge_type=badge_type,
            criteria=criteria, points=points, **kw,
        )

    def _create_user(self, username="learner", password="testpass123"):
        return User.objects.create_user(username=username, password=password)

    def _login(self, username="learner", password="testpass123"):
        self.client.login(username=username, password=password)

    def _complete_via_modules(self, slug):
        """POST to /modules/<slug>/complete/ (AJAX style)."""
        return self.client.post(
            reverse("modules:complete", kwargs={"slug": slug}),
            HTTP_ACCEPT="application/json",
        )

    def _complete_via_progress(self, slug):
        """POST to /progress/complete/<slug>/."""
        return self.client.post(
            reverse("progress:complete_module", kwargs={"slug": slug}),
        )


# ---------------------------------------------------------------------------
# 1. Complete all beginner modules
# ---------------------------------------------------------------------------

class TestCompleteAllBeginnerModules(TestCase, _CompletionTestMixin):
    """
    Create 3 beginner modules → complete all 3 → verify level_completion
    badge is awarded → verify leaderboard reflects all completions →
    verify progress overview shows correct stats.
    """

    def setUp(self):
        self.cat = self._create_category()
        self.mods = [
            self._create_module(self.cat, f"Beginner {i}", f"beginner-{i}",
                                difficulty="beginner", order=i)
            for i in range(1, 4)
        ]
        self.badge_level = self._create_badge(
            "Beginner Graduate", "beginner-graduate",
            badge_type="level_completion",
            criteria={"difficulty": "beginner", "all_completed": True},
            points=50,
        )
        self.user = self._create_user()

    def test_complete_all_beginner_modules(self):
        self._login()

        for mod in self.mods:
            resp = self._complete_via_modules(mod.slug)
            self.assertEqual(resp.status_code, 200)
            self.assertTrue(resp.json()["success"])

        # Level completion badge awarded
        self.assertTrue(
            UserBadge.objects.filter(user=self.user, badge=self.badge_level).exists()
        )

        # Leaderboard reflects all completions
        entry = LeaderboardEntry.objects.get(user=self.user)
        self.assertEqual(entry.modules_completed, 3)
        self.assertGreaterEqual(entry.total_points, 50)

        # Progress overview shows correct stats
        resp = self.client.get(
            reverse("progress:overview"), HTTP_ACCEPT="application/json",
        )
        data = resp.json()
        self.assertEqual(data["completed"], 3)
        self.assertEqual(data["completion_percentage"], 100.0)


# ---------------------------------------------------------------------------
# 2. Complete modules across difficulty levels
# ---------------------------------------------------------------------------

class TestCompleteModulesAcrossDifficultyLevels(TestCase, _CompletionTestMixin):
    """
    Complete 1 beginner, 1 intermediate, 1 advanced → verify
    'explored_all_levels' special badge is awarded → verify progress stats.
    """

    def setUp(self):
        self.cat = self._create_category()
        self.mod_beg = self._create_module(
            self.cat, "Beginner Mod", "beg-mod", difficulty="beginner",
        )
        self.mod_int = self._create_module(
            self.cat, "Intermediate Mod", "int-mod", difficulty="intermediate",
        )
        self.mod_adv = self._create_module(
            self.cat, "Advanced Mod", "adv-mod", difficulty="advanced",
        )
        self.badge_explorer = self._create_badge(
            "Explorer", "explorer",
            badge_type="special",
            criteria={"explored_all_levels": True},
            points=15,
        )
        self.user = self._create_user()

    def test_complete_across_levels_awards_explorer_badge(self):
        self._login()

        for slug in ("beg-mod", "int-mod", "adv-mod"):
            resp = self._complete_via_modules(slug)
            self.assertEqual(resp.status_code, 200)

        # Explorer badge awarded
        self.assertTrue(
            UserBadge.objects.filter(user=self.user, badge=self.badge_explorer).exists()
        )

        # Progress stats
        resp = self.client.get(
            reverse("progress:overview"), HTTP_ACCEPT="application/json",
        )
        data = resp.json()
        self.assertEqual(data["completed"], 3)
        self.assertEqual(data["total_modules"], 3)
        self.assertEqual(data["completion_percentage"], 100.0)


# ---------------------------------------------------------------------------
# 3. Idempotent completion
# ---------------------------------------------------------------------------

class TestIdempotentCompletion(TestCase, _CompletionTestMixin):
    """
    Complete a module twice → verify only 1 completion record exists →
    verify badge not awarded twice → verify leaderboard points don't double.
    """

    def setUp(self):
        self.cat = self._create_category()
        self.mod = self._create_module(
            self.cat, "Idempotent Mod", "idempotent-mod",
        )
        self.badge = self._create_badge(
            "First Steps", "first-steps",
            badge_type="module_completion",
            criteria={"modules_completed": 1},
            points=10,
        )
        self.user = self._create_user()

    def test_double_completion_is_idempotent(self):
        self._login()

        # Complete the module twice
        resp1 = self._complete_via_modules(self.mod.slug)
        self.assertEqual(resp1.status_code, 200)
        resp2 = self._complete_via_modules(self.mod.slug)
        self.assertEqual(resp2.status_code, 200)

        # Only 1 UserProgress record
        self.assertEqual(
            UserProgress.objects.filter(
                user=self.user, module=self.mod, status="completed",
            ).count(),
            1,
        )

        # Badge awarded exactly once
        self.assertEqual(
            UserBadge.objects.filter(user=self.user, badge=self.badge).count(),
            1,
        )

        # Leaderboard points not doubled
        entry = LeaderboardEntry.objects.get(user=self.user)
        self.assertEqual(entry.total_points, 10)
        self.assertEqual(entry.modules_completed, 1)


# ---------------------------------------------------------------------------
# 4. Completion via different endpoints
# ---------------------------------------------------------------------------

class TestCompletionViaDifferentEndpoints(TestCase, _CompletionTestMixin):
    """
    Complete via /modules/<slug>/complete/ (AJAX) vs
    /progress/complete/<slug>/ → both should produce the same end state.
    """

    def setUp(self):
        self.cat = self._create_category()
        self.mod_a = self._create_module(
            self.cat, "Module A", "module-a", order=1,
        )
        self.mod_b = self._create_module(
            self.cat, "Module B", "module-b", order=2,
        )
        self.badge = self._create_badge(
            "First Steps", "first-steps",
            badge_type="module_completion",
            criteria={"modules_completed": 1},
            points=10,
        )
        self.user = self._create_user()

    def test_modules_endpoint_completion(self):
        self._login()
        resp = self._complete_via_modules("module-a")
        self.assertEqual(resp.status_code, 200)

        progress = UserProgress.objects.get(user=self.user, module=self.mod_a)
        self.assertEqual(progress.status, "completed")
        self.assertIsNotNone(progress.completed_at)

    def test_progress_endpoint_completion(self):
        self._login()
        resp = self._complete_via_progress("module-b")
        self.assertEqual(resp.status_code, 200)

        progress = UserProgress.objects.get(user=self.user, module=self.mod_b)
        self.assertEqual(progress.status, "completed")
        self.assertIsNotNone(progress.completed_at)

    def test_both_endpoints_produce_same_end_state(self):
        """Complete mod_a via modules endpoint, mod_b via progress endpoint.
        Both should result in identical progress/badge/leaderboard state."""
        self._login()

        self._complete_via_modules("module-a")
        self._complete_via_progress("module-b")

        for mod in (self.mod_a, self.mod_b):
            progress = UserProgress.objects.get(user=self.user, module=mod)
            self.assertEqual(progress.status, "completed")
            self.assertIsNotNone(progress.completed_at)

        # Badge earned (only once, despite 2 completions)
        self.assertEqual(
            UserBadge.objects.filter(user=self.user, badge=self.badge).count(),
            1,
        )

        # Leaderboard reflects both completions
        entry = LeaderboardEntry.objects.get(user=self.user)
        self.assertEqual(entry.modules_completed, 2)


# ---------------------------------------------------------------------------
# 5. Completion triggers full signal chain
# ---------------------------------------------------------------------------

class TestCompletionTriggersFullSignalChain(TestCase, _CompletionTestMixin):
    """
    Complete a module → verify: UserProgress saved → activity log created →
    badges checked → leaderboard updated → ranks recalculated.
    Test the entire chain in one flow.
    """

    def setUp(self):
        self.cat = self._create_category()
        self.mod = self._create_module(
            self.cat, "Signal Chain Mod", "signal-chain-mod",
        )
        self.badge = self._create_badge(
            "First Steps", "first-steps",
            badge_type="module_completion",
            criteria={"modules_completed": 1},
            points=10,
        )
        self.user = self._create_user()

    def test_full_signal_chain_on_completion(self):
        self._login()

        # Complete the module
        resp = self._complete_via_modules(self.mod.slug)
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(resp.json()["success"])

        # 1. UserProgress saved with completed status
        progress = UserProgress.objects.get(user=self.user, module=self.mod)
        self.assertEqual(progress.status, "completed")
        self.assertIsNotNone(progress.completed_at)

        # 2. Activity log created (signal creates module_accessed on
        #    get_or_create, then the view's save triggers module_completed
        #    or the signal handles it)
        activity_types = list(
            ActivityLog.objects.filter(user=self.user)
            .values_list("activity_type", flat=True)
        )
        # At minimum we expect a module_accessed (from creation) and
        # badge_earned (from check_and_award_badges)
        self.assertTrue(len(activity_types) >= 1)

        # 3. Badge checked and awarded
        self.assertTrue(
            UserBadge.objects.filter(user=self.user, badge=self.badge).exists()
        )

        # 4. Leaderboard updated
        entry = LeaderboardEntry.objects.get(user=self.user)
        self.assertEqual(entry.modules_completed, 1)
        self.assertGreaterEqual(entry.total_points, 10)

        # 5. Ranks recalculated (single user → rank 1)
        entry.refresh_from_db()
        self.assertEqual(entry.rank, 1)


# ---------------------------------------------------------------------------
# 6. Multiple users completing same module
# ---------------------------------------------------------------------------

class TestMultipleUsersCompletingSameModule(TestCase, _CompletionTestMixin):
    """
    User A and User B both complete the same module → verify each has their
    own progress, badges, and leaderboard entries → verify ranks are correct.
    """

    def setUp(self):
        self.cat = self._create_category()
        self.mod = self._create_module(
            self.cat, "Shared Module", "shared-module",
        )
        self.badge = self._create_badge(
            "First Steps", "first-steps",
            badge_type="module_completion",
            criteria={"modules_completed": 1},
            points=10,
        )
        self.user_a = self._create_user("user_a", "pass_a_123")
        self.user_b = self._create_user("user_b", "pass_b_123")

    def test_two_users_complete_same_module(self):
        # User A completes
        self._login("user_a", "pass_a_123")
        resp = self._complete_via_modules(self.mod.slug)
        self.assertEqual(resp.status_code, 200)

        # User B completes
        self._login("user_b", "pass_b_123")
        resp = self._complete_via_modules(self.mod.slug)
        self.assertEqual(resp.status_code, 200)

        # Each user has their own progress record
        for user in (self.user_a, self.user_b):
            progress = UserProgress.objects.get(user=user, module=self.mod)
            self.assertEqual(progress.status, "completed")

        # Each user earned the badge independently
        for user in (self.user_a, self.user_b):
            self.assertTrue(
                UserBadge.objects.filter(user=user, badge=self.badge).exists()
            )

        # Each user has a leaderboard entry
        entry_a = LeaderboardEntry.objects.get(user=self.user_a)
        entry_b = LeaderboardEntry.objects.get(user=self.user_b)
        self.assertEqual(entry_a.modules_completed, 1)
        self.assertEqual(entry_b.modules_completed, 1)
        self.assertEqual(entry_a.total_points, 10)
        self.assertEqual(entry_b.total_points, 10)

        # Ranks are assigned (both have same points, so consecutive ranks)
        ranks = sorted([entry_a.rank, entry_b.rank])
        self.assertEqual(ranks, [1, 2])
