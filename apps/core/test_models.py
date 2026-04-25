"""Unit tests for core app models (Task 10.1.1)."""

from django.db import IntegrityError
from django.test import TestCase

from apps.core.models import Category, DifficultyLevel, Module, ModuleContent


class CategoryModelTests(TestCase):
    """Tests for the Category model."""

    @classmethod
    def setUpTestData(cls):
        cls.category = Category.objects.create(
            name='Models', slug='models', icon='database',
            description='Django models', order=1,
        )

    def test_str(self):
        self.assertEqual(str(self.category), 'Models')

    def test_name_unique(self):
        with self.assertRaises(IntegrityError):
            Category.objects.create(
                name='Models', slug='models-dup', icon='x',
                description='dup', order=2,
            )

    def test_slug_unique(self):
        with self.assertRaises(IntegrityError):
            Category.objects.create(
                name='Models Dup', slug='models', icon='x',
                description='dup', order=2,
            )

    def test_order_default(self):
        cat = Category.objects.create(
            name='Views', slug='views', icon='eye', description='Views',
        )
        self.assertEqual(cat.order, 0)

    def test_ordering(self):
        Category.objects.create(
            name='Templates', slug='templates', icon='t',
            description='Templates', order=0,
        )
        slugs = list(Category.objects.values_list('slug', flat=True))
        self.assertEqual(slugs, ['templates', 'models'])

    def test_verbose_name_plural(self):
        self.assertEqual(Category._meta.verbose_name_plural, 'Categories')


class DifficultyLevelTests(TestCase):
    """Tests for the DifficultyLevel TextChoices."""

    def test_values(self):
        self.assertEqual(DifficultyLevel.BEGINNER, 'beginner')
        self.assertEqual(DifficultyLevel.INTERMEDIATE, 'intermediate')
        self.assertEqual(DifficultyLevel.ADVANCED, 'advanced')

    def test_labels(self):
        self.assertEqual(DifficultyLevel.BEGINNER.label, 'Beginner')
        self.assertEqual(DifficultyLevel.INTERMEDIATE.label, 'Intermediate')
        self.assertEqual(DifficultyLevel.ADVANCED.label, 'Advanced')

    def test_choices_length(self):
        self.assertEqual(len(DifficultyLevel.choices), 3)


class ModuleModelTests(TestCase):
    """Tests for the Module model."""

    @classmethod
    def setUpTestData(cls):
        cls.category = Category.objects.create(
            name='Models', slug='models', icon='database',
            description='Django models', order=1,
        )
        cls.module = Module.objects.create(
            title='Intro to Models', slug='intro-models',
            description='Learn about Django models',
            category=cls.category, difficulty=DifficultyLevel.BEGINNER,
            order=1, estimated_time=30,
        )

    def test_str(self):
        self.assertEqual(str(self.module), 'Intro to Models')

    def test_slug_unique(self):
        with self.assertRaises(IntegrityError):
            Module.objects.create(
                title='Another', slug='intro-models',
                description='dup', category=self.category,
                difficulty='beginner', order=2, estimated_time=10,
            )

    def test_is_published_default(self):
        self.assertTrue(self.module.is_published)

    def test_order_default(self):
        m = Module.objects.create(
            title='No Order', slug='no-order', description='test',
            category=self.category, difficulty='beginner', estimated_time=5,
        )
        self.assertEqual(m.order, 0)

    def test_ordering(self):
        Module.objects.create(
            title='Advanced Module', slug='adv-mod', description='adv',
            category=self.category, difficulty=DifficultyLevel.ADVANCED,
            order=1, estimated_time=60,
        )
        titles = list(Module.objects.values_list('title', flat=True))
        # ordering is ['difficulty', 'order'] — 'advanced' < 'beginner' alphabetically
        self.assertEqual(titles[0], 'Advanced Module')
        self.assertEqual(titles[-1], 'Intro to Models')

    def test_category_cascade_delete(self):
        cat = Category.objects.create(
            name='Temp', slug='temp', icon='x', description='temp', order=99,
        )
        Module.objects.create(
            title='Temp Mod', slug='temp-mod', description='temp',
            category=cat, difficulty='beginner', estimated_time=5,
        )
        cat.delete()
        self.assertFalse(Module.objects.filter(slug='temp-mod').exists())

    def test_prerequisites_m2m(self):
        prereq = Module.objects.create(
            title='Prereq', slug='prereq', description='prereq',
            category=self.category, difficulty='beginner', estimated_time=10,
        )
        self.module.prerequisites.add(prereq)
        self.assertIn(prereq, self.module.prerequisites.all())
        # symmetrical=False: prereq should NOT have self.module as prerequisite
        self.assertNotIn(self.module, prereq.prerequisites.all())

    def test_auto_now_add_created_at(self):
        self.assertIsNotNone(self.module.created_at)

    def test_auto_now_updated_at(self):
        self.assertIsNotNone(self.module.updated_at)

    def test_indexes_exist(self):
        index_fields = [
            idx.fields for idx in Module._meta.indexes
        ]
        self.assertIn(['difficulty', 'order'], index_fields)
        self.assertIn(['category', 'difficulty'], index_fields)
        self.assertIn(['is_published', 'difficulty'], index_fields)

    def test_related_name_modules(self):
        self.assertIn(self.module, self.category.modules.all())


class ModuleContentModelTests(TestCase):
    """Tests for the ModuleContent model."""

    @classmethod
    def setUpTestData(cls):
        cls.category = Category.objects.create(
            name='Core', slug='core', icon='star', description='Core', order=0,
        )
        cls.module = Module.objects.create(
            title='Test Module', slug='test-module', description='test',
            category=cls.category, difficulty='beginner',
            estimated_time=10, order=1,
        )
        cls.content = ModuleContent.objects.create(
            module=cls.module, title='Introduction',
            content_type='explanation', content='Some content', order=1,
        )

    def test_str(self):
        self.assertEqual(str(self.content), 'Test Module - Introduction')

    def test_content_type_choices(self):
        valid_types = [c[0] for c in ModuleContent.CONTENT_TYPE_CHOICES]
        self.assertEqual(
            valid_types, ['explanation', 'code_example', 'demo', 'quiz']
        )

    def test_code_snippet_blank_default(self):
        self.assertEqual(self.content.code_snippet, '')

    def test_order_default(self):
        c = ModuleContent.objects.create(
            module=self.module, title='No Order',
            content_type='explanation', content='text',
        )
        self.assertEqual(c.order, 0)

    def test_ordering(self):
        ModuleContent.objects.create(
            module=self.module, title='First',
            content_type='explanation', content='first', order=0,
        )
        titles = list(
            ModuleContent.objects.filter(module=self.module)
            .values_list('title', flat=True)
        )
        self.assertEqual(titles[0], 'First')

    def test_module_cascade_delete(self):
        mod = Module.objects.create(
            title='Temp', slug='temp-mc', description='temp',
            category=self.category, difficulty='beginner', estimated_time=5,
        )
        ModuleContent.objects.create(
            module=mod, title='Gone', content_type='explanation', content='x',
        )
        mod.delete()
        self.assertFalse(ModuleContent.objects.filter(title='Gone').exists())

    def test_related_name_contents(self):
        self.assertIn(self.content, self.module.contents.all())
