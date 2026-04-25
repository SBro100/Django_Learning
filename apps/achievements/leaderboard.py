"""Leaderboard calculation logic.

Provides helpers to update individual ``LeaderboardEntry`` records and
recalculate ranks across the entire leaderboard.
"""

from django.db.models import Sum

from apps.achievements.models import LeaderboardEntry, UserBadge
from apps.progress.models import UserProgress


def update_leaderboard(user):
    """Create or update the ``LeaderboardEntry`` for *user*.

    Calculates:
    - **total_points** – sum of ``Badge.points`` for every badge the user has
      earned (via ``UserBadge``).
    - **modules_completed** – count of ``UserProgress`` records with
      ``status='completed'``.

    Returns the updated ``LeaderboardEntry`` instance.
    """
    total_points = (
        UserBadge.objects.filter(user=user)
        .aggregate(total=Sum('badge__points'))['total']
    ) or 0

    modules_completed = UserProgress.objects.filter(
        user=user, status='completed',
    ).count()

    entry, _created = LeaderboardEntry.objects.get_or_create(
        user=user,
        defaults={
            'total_points': total_points,
            'modules_completed': modules_completed,
        },
    )

    if not _created:
        entry.total_points = total_points
        entry.modules_completed = modules_completed
        entry.save(update_fields=['total_points', 'modules_completed'])

    return entry


def recalculate_all_ranks():
    """Re-rank every ``LeaderboardEntry`` by points then modules completed.

    Entries are ordered by ``total_points`` descending, then
    ``modules_completed`` descending.  Ranks are assigned sequentially
    (1, 2, 3, …) with no gaps — tied scores receive consecutive ranks.

    Uses ``bulk_update`` for efficiency.

    Returns the number of entries updated.
    """
    entries = list(
        LeaderboardEntry.objects.order_by(
            '-total_points', '-modules_completed',
        )
    )

    for rank, entry in enumerate(entries, start=1):
        entry.rank = rank

    if entries:
        LeaderboardEntry.objects.bulk_update(entries, ['rank'])

    return len(entries)
