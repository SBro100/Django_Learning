from django.test import TestCase, RequestFactory
from django.urls import reverse

from apps.core.models import Category, Module, DifficultyLevel


class HomeViewTestBase(TestCase):
    """Base class with shared fixtures for HomeView tests."""

    @classmethod
    def setUpTestData(cls):
        cls.cat_models = Category.objects.create(
            name='Models', slug='models', icon='database',
            description='Django models', order=1,
        )
        cls.cat_views = Category.objects.create(
            name='Views', slug='views', icon='eye',
            description='Django views', order=2,
        )
        cls.mod_beginner = Module.objects.create(
            title='Intro to Models',
            slug='intro-models',
            description='Learn about Django models and ORM basics',
            category=cls.cat_models,
            difficulty=DifficultyLevel.BEGINNER,
            order=1,
            estimated_time=30,
            is_published=True,
        )
        cls.mod_intermediate = Module.objects.create(
            title='Advanced Views',
            slug='advanced-views',
            description='Class-based views and mixins',
            category=cls.cat_views,
            difficulty=DifficultyLevel.INTERMEDIATE,
            order=1,
            estimated_time=45,
            is_published=True,
        )
        cls.mod_advanced = Module.objects.create(
            title='Async Django',
            slug='async-django',
            description='Asynchronous views and channels',
            category=cls.cat_views,
            difficulty=DifficultyLevel.ADVANCED,
            order=2,
            estimated_time=60,
            is_published=True,
        )
        cls.mod_unpublished = Module.objects.create(
            title='Draft Module',
            slug='draft-module',
            description='This is not published yet',
            category=cls.cat_models,
            difficulty=DifficultyLevel.BEGINNER,
            order=99,
            estimated_time=10,
            is_published=False,
        )
        cls.home_url = reverse('core:home')


class HomeViewBasicTest(HomeViewTestBase):
    """Tests for basic HomeView listing."""

    def test_home_page_loads(self):
        response = self.client.get(self.home_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'core/home.html')

    def test_only_published_modules_shown(self):
        response = self.client.get(self.home_url)
        modules = response.context['modules']
        self.assertEqual(modules.count(), 3)
        slugs = list(modules.values_list('slug', flat=True))
        self.assertNotIn('draft-module', slugs)

    def test_context_has_total_module_count(self):
        response = self.client.get(self.home_url)
        self.assertEqual(response.context['total_module_count'], 3)

    def test_context_has_result_count(self):
        response = self.client.get(self.home_url)
        self.assertEqual(response.context['result_count'], 3)

    def test_context_has_difficulty_choices(self):
        response = self.client.get(self.home_url)
        choices = response.context['difficulty_choices']
        values = [c[0] for c in choices]
        self.assertIn('beginner', values)
        self.assertIn('intermediate', values)
        self.assertIn('advanced', values)

    def test_context_has_categories(self):
        response = self.client.get(self.home_url)
        categories = response.context['categories']
        self.assertTrue(categories.exists())

    def test_categories_have_module_count(self):
        response = self.client.get(self.home_url)
        cat = response.context['categories'].get(slug='models')
        self.assertEqual(cat.module_count, 1)  # only published

    def test_grouped_modules_in_context(self):
        response = self.client.get(self.home_url)
        self.assertEqual(len(response.context['beginner_modules']), 1)
        self.assertEqual(len(response.context['intermediate_modules']), 1)
        self.assertEqual(len(response.context['advanced_modules']), 1)


class HomeViewDifficultyFilterTest(HomeViewTestBase):
    """Tests for difficulty filtering (task 3.2.3)."""

    def test_filter_beginner(self):
        response = self.client.get(self.home_url, {'difficulty': 'beginner'})
        modules = response.context['modules']
        self.assertEqual(modules.count(), 1)
        self.assertEqual(modules.first().slug, 'intro-models')

    def test_filter_intermediate(self):
        response = self.client.get(self.home_url, {'difficulty': 'intermediate'})
        modules = response.context['modules']
        self.assertEqual(modules.count(), 1)
        self.assertEqual(modules.first().slug, 'advanced-views')

    def test_filter_advanced(self):
        response = self.client.get(self.home_url, {'difficulty': 'advanced'})
        modules = response.context['modules']
        self.assertEqual(modules.count(), 1)
        self.assertEqual(modules.first().slug, 'async-django')

    def test_current_difficulty_in_context(self):
        response = self.client.get(self.home_url, {'difficulty': 'beginner'})
        self.assertEqual(response.context['current_difficulty'], 'beginner')

    def test_no_difficulty_filter_returns_all(self):
        response = self.client.get(self.home_url)
        self.assertEqual(response.context['modules'].count(), 3)
        self.assertEqual(response.context['current_difficulty'], '')

    def test_invalid_difficulty_returns_empty(self):
        response = self.client.get(self.home_url, {'difficulty': 'expert'})
        self.assertEqual(response.context['modules'].count(), 0)

    def test_difficulty_filter_preserves_category(self):
        response = self.client.get(self.home_url, {
            'difficulty': 'beginner', 'category': 'models'
        })
        modules = response.context['modules']
        self.assertEqual(modules.count(), 1)
        self.assertEqual(response.context['current_category'], 'models')


class HomeViewCategoryFilterTest(HomeViewTestBase):
    """Tests for category filtering (task 3.2.4)."""

    def test_filter_by_category(self):
        response = self.client.get(self.home_url, {'category': 'models'})
        modules = response.context['modules']
        self.assertEqual(modules.count(), 1)
        self.assertEqual(modules.first().category.slug, 'models')

    def test_filter_by_views_category(self):
        response = self.client.get(self.home_url, {'category': 'views'})
        modules = response.context['modules']
        self.assertEqual(modules.count(), 2)

    def test_current_category_in_context(self):
        response = self.client.get(self.home_url, {'category': 'views'})
        self.assertEqual(response.context['current_category'], 'views')

    def test_category_filter_preserves_difficulty(self):
        response = self.client.get(self.home_url, {
            'category': 'views', 'difficulty': 'advanced'
        })
        modules = response.context['modules']
        self.assertEqual(modules.count(), 1)
        self.assertEqual(modules.first().slug, 'async-django')

    def test_invalid_category_returns_empty(self):
        response = self.client.get(self.home_url, {'category': 'nonexistent'})
        self.assertEqual(response.context['modules'].count(), 0)


class HomeViewSearchTest(HomeViewTestBase):
    """Tests for search functionality (task 3.2.5)."""

    def test_search_by_title(self):
        response = self.client.get(self.home_url, {'q': 'Async'})
        modules = response.context['modules']
        self.assertEqual(modules.count(), 1)
        self.assertEqual(modules.first().slug, 'async-django')

    def test_search_by_description(self):
        response = self.client.get(self.home_url, {'q': 'ORM basics'})
        modules = response.context['modules']
        self.assertEqual(modules.count(), 1)
        self.assertEqual(modules.first().slug, 'intro-models')

    def test_search_case_insensitive(self):
        response = self.client.get(self.home_url, {'q': 'async'})
        self.assertEqual(response.context['modules'].count(), 1)

    def test_search_query_in_context(self):
        response = self.client.get(self.home_url, {'q': 'models'})
        self.assertEqual(response.context['search_query'], 'models')

    def test_search_result_count_in_context(self):
        response = self.client.get(self.home_url, {'q': 'Django'})
        self.assertIn('result_count', response.context)
        self.assertGreater(response.context['result_count'], 0)

    def test_search_no_results(self):
        response = self.client.get(self.home_url, {'q': 'zzzznotfound'})
        self.assertEqual(response.context['modules'].count(), 0)
        self.assertEqual(response.context['result_count'], 0)

    def test_search_preserves_filters(self):
        response = self.client.get(self.home_url, {
            'q': 'views', 'difficulty': 'intermediate'
        })
        modules = response.context['modules']
        self.assertEqual(modules.count(), 1)
        self.assertEqual(response.context['search_query'], 'views')
        self.assertEqual(response.context['current_difficulty'], 'intermediate')

    def test_empty_search_returns_all(self):
        response = self.client.get(self.home_url, {'q': ''})
        self.assertEqual(response.context['modules'].count(), 3)


class HomeViewActiveFiltersTest(HomeViewTestBase):
    """Tests for active filter state tracking."""

    def test_no_filters_active(self):
        response = self.client.get(self.home_url)
        self.assertFalse(response.context['has_active_filters'])

    def test_difficulty_filter_active(self):
        response = self.client.get(self.home_url, {'difficulty': 'beginner'})
        self.assertTrue(response.context['has_active_filters'])

    def test_category_filter_active(self):
        response = self.client.get(self.home_url, {'category': 'models'})
        self.assertTrue(response.context['has_active_filters'])

    def test_search_filter_active(self):
        response = self.client.get(self.home_url, {'q': 'test'})
        self.assertTrue(response.context['has_active_filters'])


class HomeViewTemplateTest(HomeViewTestBase):
    """Tests for template rendering."""

    def test_module_card_component_used(self):
        response = self.client.get(self.home_url)
        # The module card should render module titles
        self.assertContains(response, 'Intro to Models')
        self.assertContains(response, 'Advanced Views')
        self.assertContains(response, 'Async Django')

    def test_difficulty_badges_rendered(self):
        response = self.client.get(self.home_url)
        self.assertContains(response, 'Beginner')
        self.assertContains(response, 'Intermediate')
        self.assertContains(response, 'Advanced')

    def test_search_form_present(self):
        response = self.client.get(self.home_url)
        self.assertContains(response, 'id="search-input"')
        self.assertContains(response, 'name="q"')

    def test_difficulty_filter_pills_present(self):
        response = self.client.get(self.home_url)
        self.assertContains(response, 'Filter by difficulty')

    def test_category_filter_pills_present(self):
        response = self.client.get(self.home_url)
        self.assertContains(response, 'Filter by category')

    def test_empty_state_shown_when_no_results(self):
        response = self.client.get(self.home_url, {'q': 'zzzznotfound'})
        self.assertContains(response, 'No modules found')

    def test_search_results_count_shown(self):
        response = self.client.get(self.home_url, {'q': 'Async'})
        self.assertContains(response, 'Found')
        self.assertContains(response, '1')
        self.assertContains(response, 'result')

    def test_active_filters_display(self):
        response = self.client.get(self.home_url, {'difficulty': 'beginner'})
        self.assertContains(response, 'Active filters')
        self.assertContains(response, 'Clear all')

    def test_module_links_to_detail(self):
        response = self.client.get(self.home_url)
        detail_url = reverse('modules:detail', args=['intro-models'])
        self.assertContains(response, detail_url)

    def test_unpublished_not_in_html(self):
        response = self.client.get(self.home_url)
        self.assertNotContains(response, 'Draft Module')
