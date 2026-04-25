from collections import OrderedDict

from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Sum
from django.http import JsonResponse
from django.views.generic import TemplateView

from apps.achievements.models import Badge, LeaderboardEntry, UserBadge


@login_required
def check_badges(request):
    """Return any badges earned by the current user that haven't been notified.

    Uses a session key to track which badges the user has already been
    notified about, so each badge notification is shown only once.
    """
    notified_key = 'notified_badge_ids'
    notified_ids = set(request.session.get(notified_key, []))

    user_badges = (
        UserBadge.objects.filter(user=request.user)
        .select_related('badge')
        .order_by('-earned_at')
    )

    unnotified = []
    new_notified_ids = list(notified_ids)

    for ub in user_badges:
        if ub.badge.pk not in notified_ids:
            unnotified.append({
                'name': ub.badge.name,
                'icon': ub.badge.icon,
                'description': ub.badge.description,
            })
            new_notified_ids.append(ub.badge.pk)

    # Update session so these badges aren't returned again
    if unnotified:
        request.session[notified_key] = new_notified_ids

    return JsonResponse({'badges': unnotified})


BADGE_TYPE_ORDER = ['module_completion', 'level_completion', 'streak', 'special']
BADGE_TYPE_LABELS = {
    'module_completion': 'Module Completion',
    'level_completion': 'Level Completion',
    'streak': 'Streaks',
    'special': 'Special',
}


class AchievementsView(LoginRequiredMixin, TemplateView):
    """Full achievements page showing all badges and earned status."""

    template_name = 'achievements/index.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        all_badges = Badge.objects.all().order_by('badge_type', 'points')
        earned_qs = UserBadge.objects.filter(user=user).select_related('badge')
        earned_map = {ub.badge_id: ub.earned_at for ub in earned_qs}
        earned_ids = set(earned_map.keys())

        total_points = (
            UserBadge.objects.filter(user=user)
            .aggregate(total=Sum('badge__points'))['total']
            or 0
        )

        # Group badges by type in a fixed display order
        badges_by_type = OrderedDict()
        for bt in BADGE_TYPE_ORDER:
            badges_by_type[bt] = {
                'label': BADGE_TYPE_LABELS[bt],
                'badges': [],
            }

        for badge in all_badges:
            bt = badge.badge_type
            if bt not in badges_by_type:
                badges_by_type[bt] = {
                    'label': bt.replace('_', ' ').title(),
                    'badges': [],
                }
            badges_by_type[bt]['badges'].append({
                'badge': badge,
                'earned': badge.pk in earned_ids,
                'earned_at': earned_map.get(badge.pk),
            })

        context.update({
            'all_badges': all_badges,
            'earned_badges': earned_ids,
            'earned_count': len(earned_ids),
            'total_badges': all_badges.count(),
            'total_points': total_points,
            'badges_by_type': badges_by_type,
        })
        return context


class LeaderboardView(TemplateView):
    """Public leaderboard page showing top learners by points."""

    template_name = 'achievements/leaderboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        entries = (
            LeaderboardEntry.objects.order_by('rank')
            .select_related('user')[:50]
        )

        current_user_entry = None
        if self.request.user.is_authenticated:
            try:
                current_user_entry = LeaderboardEntry.objects.select_related(
                    'user',
                ).get(user=self.request.user)
            except LeaderboardEntry.DoesNotExist:
                pass

        context.update({
            'entries': entries,
            'current_user_entry': current_user_entry,
            'total_learners': LeaderboardEntry.objects.count(),
        })
        return context
