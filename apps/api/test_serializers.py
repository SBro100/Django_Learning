"""Tests for the DRF serializers in apps/api/serializers.py (Task 10.1.3).

NOTE: CodeExecutionSerializer (apps/code_executor) is tested separately
in apps/code_executor/test_api.py — no duplication here.
"""

from django.contrib.auth.models import User
from django.test import TestCase

from apps.achievements.models import Badge, LeaderboardEntry, UserBadge
from apps.api.serializers import (
    ActivityLogSerializer,
    BadgeSerializer,
    CategorySerializer,
    LeaderboardEntrySerializer,
    ModuleContentSerializer,
    ModuleDetailSerializer,
    ModuleListSerializer,
    ProgressSummarySerializer,
    UserBadgeSerializer,
    UserProgressSerializer,
)
from apps.core.models import Category, Module, ModuleContent
from apps.progress.models import ActivityLog, UserProgress


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_category(**overrides):
    defaults = dict(name="Models", slug="models", icon="fa-database",
                    description="Learn about models", order=1)
    defaults.update(overrides)
    return Category.objects.create(**defaults)


def _make_module(category=None, **overrides):
    if category is None:
        category = _make_category()
    defaults = dict(title="Intro to Models", slug="intro-models",
                    description="A beginner module", category=category,
                    difficulty="beginner", order=1, estimated_time=30,
                    is_published=True)
    defaults.update(overrides)
    return Module.objects.create(**defaults)


def _make_user(**overrides):
    defaults = dict(username="learner", password="testpass123")
    defaults.update(overrides)
    return User.objects.create_user(**defaults)


# ---------------------------------------------------------------------------
# 1. CategorySerializer
# ---------------------------------------------------------------------------

class TestCategorySerializer(TestCase):
    """CategorySerializer — serializes all fields, round-trip validation."""

    def test_serializes_all_fields(self):
        cat = _make_category()
        data = CategorySerializer(cat).data
        self.assertEqual(set(data.keys()),
                         {"id", "name", "slug", "icon", "description", "order"})
        self.assertEqual(data["name"], "Models")
        self.assertEqual(data["slug"], "models")

    def test_round_trip_validation(self):
        payload = {"name": "Views", "slug": "views", "icon": "fa-eye",
                   "description": "Learn views", "order": 2}
        ser = CategorySerializer(data=payload)
        self.assertTrue(ser.is_valid(), ser.errors)
        cat = ser.save()
        self.assertEqual(cat.name, "Views")

    def test_invalid_duplicate_slug(self):
        _make_category(slug="dup")
        ser = CategorySerializer(data={"name": "Other", "slug": "dup",
                                       "icon": "x", "description": "d", "order": 0})
        self.assertFalse(ser.is_valid())
        self.assertIn("slug", ser.errors)


# ---------------------------------------------------------------------------
# 2. ModuleListSerializer
# ---------------------------------------------------------------------------

class TestModuleListSerializer(TestCase):
    """ModuleListSerializer — includes category_name, correct fields."""

    def test_correct_fields(self):
        mod = _make_module()
        data = ModuleListSerializer(mod).data
        expected = {"id", "slug", "title", "description", "category_name",
                    "difficulty", "estimated_time", "is_published"}
        self.assertEqual(set(data.keys()), expected)

    def test_category_name_populated(self):
        cat = _make_category(name="Templates")
        mod = _make_module(category=cat, slug="tpl-mod")
        data = ModuleListSerializer(mod).data
        self.assertEqual(data["category_name"], "Templates")

    def test_difficulty_value(self):
        mod = _make_module(difficulty="intermediate", slug="inter-mod")
        data = ModuleListSerializer(mod).data
        self.assertEqual(data["difficulty"], "intermediate")


# ---------------------------------------------------------------------------
# 3. ModuleDetailSerializer
# ---------------------------------------------------------------------------

class TestModuleDetailSerializer(TestCase):
    """ModuleDetailSerializer — includes contents, prerequisites_list, category nested."""

    def setUp(self):
        self.cat = _make_category()
        self.mod = _make_module(category=self.cat)
        ModuleContent.objects.create(
            module=self.mod, title="Section 1",
            content_type="explanation", content="Hello", order=1,
        )

    def test_includes_contents(self):
        data = ModuleDetailSerializer(self.mod).data
        self.assertIn("contents", data)
        self.assertEqual(len(data["contents"]), 1)
        self.assertEqual(data["contents"][0]["title"], "Section 1")

    def test_includes_nested_category(self):
        data = ModuleDetailSerializer(self.mod).data
        self.assertIn("category", data)
        self.assertEqual(data["category"]["name"], self.cat.name)

    def test_prerequisites_list_empty(self):
        data = ModuleDetailSerializer(self.mod).data
        self.assertEqual(data["prerequisites_list"], [])

    def test_prerequisites_list_populated(self):
        prereq = _make_module(category=self.cat, slug="prereq-mod", title="Prereq")
        self.mod.prerequisites.add(prereq)
        data = ModuleDetailSerializer(self.mod).data
        self.assertEqual(len(data["prerequisites_list"]), 1)
        self.assertEqual(data["prerequisites_list"][0]["slug"], "prereq-mod")

    def test_includes_timestamps(self):
        data = ModuleDetailSerializer(self.mod).data
        self.assertIn("created_at", data)
        self.assertIn("updated_at", data)


# ---------------------------------------------------------------------------
# 4. ModuleContentSerializer
# ---------------------------------------------------------------------------

class TestModuleContentSerializer(TestCase):
    """ModuleContentSerializer — correct fields."""

    def test_correct_fields(self):
        mod = _make_module()
        mc = ModuleContent.objects.create(
            module=mod, title="Code Example", content_type="code_example",
            content="Some content", code_snippet="print('hi')", order=0,
        )
        data = ModuleContentSerializer(mc).data
        expected = {"id", "title", "content_type", "content", "code_snippet", "order"}
        self.assertEqual(set(data.keys()), expected)
        self.assertEqual(data["content_type"], "code_example")
        self.assertEqual(data["code_snippet"], "print('hi')")


# ---------------------------------------------------------------------------
# 5. UserProgressSerializer
# ---------------------------------------------------------------------------

class TestUserProgressSerializer(TestCase):
    """UserProgressSerializer — module slug field, read-only fields, module_title."""

    def setUp(self):
        self.user = _make_user()
        self.mod = _make_module()
        self.progress = UserProgress.objects.create(
            user=self.user, module=self.mod, status="in_progress",
        )

    def test_module_represented_as_slug(self):
        data = UserProgressSerializer(self.progress).data
        self.assertEqual(data["module"], self.mod.slug)

    def test_module_title_present(self):
        data = UserProgressSerializer(self.progress).data
        self.assertEqual(data["module_title"], self.mod.title)

    def test_read_only_fields(self):
        data = UserProgressSerializer(self.progress).data
        for field in ("started_at", "completed_at", "time_spent"):
            self.assertIn(field, data)

    def test_deserialization_with_slug(self):
        payload = {"module": self.mod.slug, "status": "completed"}
        ser = UserProgressSerializer(data=payload)
        self.assertTrue(ser.is_valid(), ser.errors)
        self.assertEqual(ser.validated_data["module"], self.mod)

    def test_invalid_slug_rejected(self):
        ser = UserProgressSerializer(data={"module": "nonexistent", "status": "in_progress"})
        self.assertFalse(ser.is_valid())
        self.assertIn("module", ser.errors)


# ---------------------------------------------------------------------------
# 6. ActivityLogSerializer
# ---------------------------------------------------------------------------

class TestActivityLogSerializer(TestCase):
    """ActivityLogSerializer — read-only fields, module_title nullable."""

    def setUp(self):
        self.user = _make_user()
        self.mod = _make_module()

    def test_all_fields_read_only(self):
        log = ActivityLog.objects.create(
            user=self.user, activity_type="module_started",
            module=self.mod, details={"key": "val"},
        )
        data = ActivityLogSerializer(log).data
        expected = {"id", "activity_type", "module_title", "details", "created_at"}
        self.assertEqual(set(data.keys()), expected)

    def test_module_title_populated(self):
        log = ActivityLog.objects.create(
            user=self.user, activity_type="module_started", module=self.mod,
        )
        data = ActivityLogSerializer(log).data
        self.assertEqual(data["module_title"], self.mod.title)

    def test_module_title_null_when_no_module(self):
        log = ActivityLog.objects.create(
            user=self.user, activity_type="login", module=None,
        )
        data = ActivityLogSerializer(log).data
        self.assertIsNone(data["module_title"])

    def test_read_only_rejects_write(self):
        """All fields are declared read-only; deserialization should accept empty."""
        ser = ActivityLogSerializer(data={})
        # All fields are read_only so nothing is required for input
        self.assertTrue(ser.is_valid(), ser.errors)


# ---------------------------------------------------------------------------
# 7. ProgressSummarySerializer
# ---------------------------------------------------------------------------

class TestProgressSummarySerializer(TestCase):
    """ProgressSummarySerializer — validates summary data structure."""

    def test_valid_data(self):
        payload = {
            "total_modules": 15,
            "completed": 5,
            "in_progress": 3,
            "completion_percentage": 33.3,
            "total_time_minutes": 120,
        }
        ser = ProgressSummarySerializer(data=payload)
        self.assertTrue(ser.is_valid(), ser.errors)
        self.assertEqual(ser.validated_data["completed"], 5)

    def test_missing_field_invalid(self):
        ser = ProgressSummarySerializer(data={"total_modules": 10})
        self.assertFalse(ser.is_valid())

    def test_serializes_dict(self):
        summary = {
            "total_modules": 10, "completed": 2, "in_progress": 1,
            "completion_percentage": 20.0, "total_time_minutes": 60,
        }
        data = ProgressSummarySerializer(summary).data
        self.assertEqual(data["total_modules"], 10)
        self.assertAlmostEqual(data["completion_percentage"], 20.0)


# ---------------------------------------------------------------------------
# 8. BadgeSerializer
# ---------------------------------------------------------------------------

class TestBadgeSerializer(TestCase):
    """BadgeSerializer — serializes all fields."""

    def test_serializes_all_fields(self):
        badge = Badge.objects.create(
            name="First Module", slug="first-module",
            description="Complete your first module",
            icon="fa-trophy", badge_type="module_completion",
            criteria={"modules_completed": 1}, points=10,
        )
        data = BadgeSerializer(badge).data
        expected = {"id", "name", "slug", "description", "icon",
                    "badge_type", "criteria", "points"}
        self.assertEqual(set(data.keys()), expected)
        self.assertEqual(data["name"], "First Module")
        self.assertEqual(data["criteria"], {"modules_completed": 1})

    def test_round_trip(self):
        payload = {
            "name": "Streak 7", "slug": "streak-7",
            "description": "7-day streak", "icon": "fa-fire",
            "badge_type": "streak",
            "criteria": {"streak_days": 7}, "points": 50,
        }
        ser = BadgeSerializer(data=payload)
        self.assertTrue(ser.is_valid(), ser.errors)
        badge = ser.save()
        self.assertEqual(badge.points, 50)


# ---------------------------------------------------------------------------
# 9. UserBadgeSerializer
# ---------------------------------------------------------------------------

class TestUserBadgeSerializer(TestCase):
    """UserBadgeSerializer — nested badge serializer."""

    def test_includes_nested_badge(self):
        user = _make_user()
        badge = Badge.objects.create(
            name="Explorer", slug="explorer",
            description="Explore all levels", icon="fa-compass",
            badge_type="special", criteria={"explored_all_levels": True},
            points=25,
        )
        ub = UserBadge.objects.create(user=user, badge=badge)
        data = UserBadgeSerializer(ub).data
        self.assertIn("badge", data)
        self.assertEqual(data["badge"]["name"], "Explorer")
        self.assertIn("earned_at", data)
        self.assertIn("id", data)

    def test_fields(self):
        user = _make_user()
        badge = Badge.objects.create(
            name="Beginner", slug="beginner-badge",
            description="d", icon="i", badge_type="level_completion",
            criteria={"difficulty": "beginner"}, points=10,
        )
        ub = UserBadge.objects.create(user=user, badge=badge)
        data = UserBadgeSerializer(ub).data
        self.assertEqual(set(data.keys()), {"id", "badge", "earned_at"})


# ---------------------------------------------------------------------------
# 10. LeaderboardEntrySerializer
# ---------------------------------------------------------------------------

class TestLeaderboardEntrySerializer(TestCase):
    """LeaderboardEntrySerializer — includes username from user."""

    def test_includes_username(self):
        user = _make_user(username="toplearner")
        entry = LeaderboardEntry.objects.create(
            user=user, total_points=100, modules_completed=5, rank=1,
        )
        data = LeaderboardEntrySerializer(entry).data
        self.assertEqual(data["username"], "toplearner")

    def test_correct_fields(self):
        user = _make_user(username="ranker")
        entry = LeaderboardEntry.objects.create(
            user=user, total_points=50, modules_completed=2, rank=3,
        )
        data = LeaderboardEntrySerializer(entry).data
        expected = {"id", "username", "total_points", "modules_completed",
                    "rank", "last_updated"}
        self.assertEqual(set(data.keys()), expected)

    def test_points_and_rank(self):
        user = _make_user(username="scorer")
        entry = LeaderboardEntry.objects.create(
            user=user, total_points=200, modules_completed=10, rank=1,
        )
        data = LeaderboardEntrySerializer(entry).data
        self.assertEqual(data["total_points"], 200)
        self.assertEqual(data["rank"], 1)
