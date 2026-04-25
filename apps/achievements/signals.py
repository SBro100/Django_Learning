"""Achievement signals — check badges when progress changes."""

from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.progress.models import UserProgress


@receiver(post_save, sender=UserProgress)
def check_badges_on_completion(sender, instance, **kwargs):
    """Award badges and update leaderboard when a module is completed."""
    if instance.status == 'completed':
        from apps.achievements.leaderboard import (
            recalculate_all_ranks,
            update_leaderboard,
        )
        from apps.achievements.models import check_and_award_badges
        from django.core.cache import cache

        check_and_award_badges(instance.user)
        update_leaderboard(instance.user)
        
        # Only recalculate ranks if cache indicates it's needed
        # This prevents expensive recalculation on every completion
        cache_key = 'leaderboard_needs_recalculation'
        if not cache.get(cache_key):
            cache.set(cache_key, True, 300)  # 5 minute cache
            recalculate_all_ranks()
