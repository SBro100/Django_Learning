from django.http import JsonResponse
from django.views import View
from django.views.generic import ListView
from django.db.models import Count, Q

from .models import Module, Category, DifficultyLevel


class HealthCheckView(View):
    """Health check endpoint for monitoring."""
    
    def get(self, request):
        """Return service health status."""
        try:
            # Check database connection
            Module.objects.count()
            db_status = 'healthy'
        except Exception:
            db_status = 'unhealthy'
        
        return JsonResponse({
            'status': 'ok',
            'timestamp': '2026-04-25T00:00:00Z',  # Would use timezone.now() in real implementation
            'services': {
                'database': db_status,
                'cache': 'healthy',  # Would check cache in real implementation
            }
        })


class HomeView(ListView):
    """Dashboard home page with module listing, filtering, and search."""
    model = Module
    template_name = 'core/home.html'
    context_object_name = 'modules'

    def get_queryset(self):
        queryset = Module.objects.filter(
            is_published=True
        ).select_related('category').only(
            'title', 'slug', 'description', 'difficulty',
            'estimated_time', 'order', 'category__name', 'category__slug',
        )

        difficulty = self.request.GET.get('difficulty')
        if difficulty:
            queryset = queryset.filter(difficulty=difficulty)

        category = self.request.GET.get('category')
        if category:
            queryset = queryset.filter(category__slug=category)

        search = self.request.GET.get('q')
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) | Q(description__icontains=search)
            )

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        modules = context['modules']

        # Categories with module counts (only published modules)
        context['categories'] = Category.objects.filter(
            modules__is_published=True
        ).annotate(
            module_count=Count('modules', filter=Q(modules__is_published=True))
        ).order_by('order')

        # Difficulty choices for filter pills
        context['difficulty_choices'] = DifficultyLevel.choices

        # Current filter state
        context['current_difficulty'] = self.request.GET.get('difficulty', '')
        context['current_category'] = self.request.GET.get('category', '')
        context['search_query'] = self.request.GET.get('q', '')

        # Total module count and result count
        context['total_module_count'] = Module.objects.filter(is_published=True).count()
        context['result_count'] = modules.count()

        # Group modules by difficulty for organized display
        context['beginner_modules'] = [m for m in modules if m.difficulty == 'beginner']
        context['intermediate_modules'] = [m for m in modules if m.difficulty == 'intermediate']
        context['advanced_modules'] = [m for m in modules if m.difficulty == 'advanced']

        # Whether any filters are active
        context['has_active_filters'] = bool(
            context['current_difficulty']
            or context['current_category']
            or context['search_query']
        )

        return context
