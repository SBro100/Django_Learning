"""Management command to rebuild the entire leaderboard from scratch."""

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db.models import Q

from apps.achievements.leaderboard import recalculate_all_ranks, update_leaderboard
from apps.achievements.models import UserBadge
from apps.progress.models import UserProgress

User = get_user_model()


class Command(BaseCommand):
    help = 'Recalculate leaderboard entries for all users with progress or badges.'

    def handle(self, *args, **options):
        users = User.objects.filter(
            Q(userprogress__isnull=False) | Q(userbadge__isnull=False),
        ).distinct()

        count = 0
        for user in users:
            update_leaderboard(user)
            count += 1

        rank_count = recalculate_all_ranks()

        self.stdout.write(
            self.style.SUCCESS(
                f'Updated {count} leaderboard entries, '
                f'recalculated {rank_count} ranks.'
            )
        )
