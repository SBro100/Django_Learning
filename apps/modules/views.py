import json

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.views.generic import DetailView

from apps.core.models import Module
from apps.progress.models import UserProgress


class ModuleDetailView(DetailView):
    """Module detail page with content, progress tracking, and navigation."""
    model = Module
    template_name = 'modules/detail.html'
    context_object_name = 'module'

    def get_queryset(self):
        return Module.objects.filter(is_published=True).select_related('category')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        module = self.object
        context['contents'] = module.contents.all()
        context['prerequisites'] = module.prerequisites.filter(is_published=True)

        # Next/previous module navigation (same difficulty, ordered by order)
        same_difficulty = Module.objects.filter(
            difficulty=module.difficulty, is_published=True
        ).order_by('order')
        context['previous_module'] = same_difficulty.filter(
            order__lt=module.order
        ).order_by('-order').first()
        context['next_module'] = same_difficulty.filter(
            order__gt=module.order
        ).order_by('order').first()

        # Progress tracking for authenticated users
        if self.request.user.is_authenticated:
            progress, created = UserProgress.objects.get_or_create(
                user=self.request.user,
                module=module,
                defaults={'status': 'in_progress'},
            )
            if not created and progress.status == 'not_started':
                progress.status = 'in_progress'
                progress.save()
            context['user_progress'] = progress

        return context


@require_POST
@login_required
def mark_module_complete(request, slug):
    """Mark a module as completed for the current user.

    Returns JSON when called via AJAX (with badges_earned), otherwise redirects.
    """
    module = get_object_or_404(Module, slug=slug, is_published=True)
    progress, _created = UserProgress.objects.get_or_create(
        user=request.user,
        module=module,
        defaults={'status': 'completed', 'completed_at': timezone.now()},
    )
    if progress.status != 'completed':
        progress.status = 'completed'
        progress.completed_at = timezone.now()
        progress.save()

    # Check for badge/achievement criteria
    from apps.achievements.models import check_and_award_badges
    new_badges = check_and_award_badges(request.user)

    # Return JSON for AJAX requests
    is_ajax = (
        request.headers.get('X-Requested-With') == 'XMLHttpRequest'
        or 'application/json' in request.headers.get('Accept', '')
    )
    if is_ajax:
        data = {
            'success': True,
            'status': 'completed',
            'message': f'Congratulations! You completed {module.title}!',
        }
        if new_badges:
            data['badges_earned'] = [
                {'name': b.name, 'icon': b.icon, 'description': b.description}
                for b in new_badges
            ]
        return JsonResponse(data)

    return redirect('modules:detail', slug=module.slug)
