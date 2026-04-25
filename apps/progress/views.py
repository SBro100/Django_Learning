import json

from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Sum
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.views.generic import TemplateView

from apps.core.models import Module
from apps.progress.models import ActivityLog, UserProgress


class ProgressOverviewView(LoginRequiredMixin, TemplateView):
    """Progress overview — serves both HTML template and JSON response."""

    template_name = 'progress/overview.html'

    def _get_progress_data(self):
        user = self.request.user
        progress_qs = UserProgress.objects.filter(user=user)

        total_modules = Module.objects.filter(is_published=True).count()
        completed = progress_qs.filter(status='completed').count()
        in_progress = progress_qs.filter(status='in_progress').count()

        total_time = progress_qs.aggregate(
            total=Sum('time_spent')
        )['total'] or 0

        recent_activity = ActivityLog.objects.filter(
            user=user,
        ).select_related('module').order_by('-created_at')[:10]

        return {
            'total_modules': total_modules,
            'completed': completed,
            'in_progress': in_progress,
            'completion_percentage': (
                round(completed / total_modules * 100, 1)
                if total_modules > 0
                else 0
            ),
            'total_time_minutes': total_time // 60,
            'recent_activity': [
                {
                    'type': a.activity_type,
                    'module': a.module.title if a.module else None,
                    'module_slug': a.module.slug if a.module else None,
                    'timestamp': a.created_at.isoformat(),
                }
                for a in recent_activity
            ],
        }

    def _wants_json(self):
        """Check if the client wants a JSON response."""
        request = self.request
        if request.GET.get('format') == 'json':
            return True
        accept = request.META.get('HTTP_ACCEPT', '')
        return 'application/json' in accept

    def get(self, request, *args, **kwargs):
        if self._wants_json():
            return JsonResponse(self._get_progress_data())
        return super().get(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(self._get_progress_data())
        return context


@require_POST
@login_required
def start_module(request, slug):
    """Start a module — creates or updates UserProgress to 'in_progress'."""
    module = get_object_or_404(Module, slug=slug, is_published=True)

    progress, created = UserProgress.objects.get_or_create(
        user=request.user,
        module=module,
        defaults={
            'status': 'in_progress',
            'started_at': timezone.now(),
        },
    )

    if not created and progress.status == 'not_started':
        progress.status = 'in_progress'
        progress.started_at = timezone.now()
        progress.save()

    return JsonResponse({
        'success': True,
        'status': progress.status,
        'message': f'Started module: {module.title}',
    })


@require_POST
@login_required
def complete_module(request, slug):
    """Complete a module — updates UserProgress to 'completed'."""
    module = get_object_or_404(Module, slug=slug, is_published=True)

    progress, created = UserProgress.objects.get_or_create(
        user=request.user,
        module=module,
        defaults={
            'status': 'completed',
            'completed_at': timezone.now(),
        },
    )

    if not created and progress.status != 'completed':
        progress.status = 'completed'
        progress.completed_at = timezone.now()
        progress.save()

    # Check for badge/achievement criteria
    from apps.achievements.models import check_and_award_badges
    new_badges = check_and_award_badges(request.user)

    response_data = {
        'success': True,
        'status': 'completed',
        'message': f'Congratulations! You completed {module.title}!',
    }
    if new_badges:
        response_data['badges_earned'] = [
            {'name': b.name, 'icon': b.icon, 'description': b.description}
            for b in new_badges
        ]

    return JsonResponse(response_data)


class ActivityHistoryView(LoginRequiredMixin, TemplateView):
    """Activity history — serves both HTML and JSON."""

    template_name = 'progress/history.html'

    def _get_history_data(self, limit=50):
        activities = ActivityLog.objects.filter(
            user=self.request.user,
        ).select_related('module').order_by('-created_at')[:limit]

        return [
            {
                'type': a.activity_type,
                'module': a.module.title if a.module else None,
                'module_slug': a.module.slug if a.module else None,
                'details': a.details,
                'timestamp': a.created_at.isoformat(),
            }
            for a in activities
        ]

    def _wants_json(self):
        request = self.request
        if request.GET.get('format') == 'json':
            return True
        accept = request.META.get('HTTP_ACCEPT', '')
        return 'application/json' in accept

    def get(self, request, *args, **kwargs):
        if self._wants_json():
            return JsonResponse({'activities': self._get_history_data()})
        return super().get(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['activities'] = self._get_history_data()
        return context
