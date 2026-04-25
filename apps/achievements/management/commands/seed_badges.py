"""
Management command to seed badge definitions for the achievements system.

Safe to run multiple times — uses get_or_create so existing badges are
not duplicated.
"""

from django.core.management.base import BaseCommand

from apps.achievements.badges import BADGE_DEFINITIONS
from apps.achievements.models import Badge


class Command(BaseCommand):
    help = "Seed the database with badge definitions."

    def handle(self, *args, **options):
        created_count = 0
        existing_count = 0

        for slug, info in BADGE_DEFINITIONS.items():
            _, created = Badge.objects.get_or_create(
                slug=slug,
                defaults={
                    'name': info['name'],
                    'description': info['description'],
                    'icon': info['icon'],
                    'badge_type': info['badge_type'],
                    'criteria': info['criteria'],
                    'points': info['points'],
                },
            )
            if created:
                created_count += 1
                self.stdout.write(f"  Created badge: {info['name']}")
            else:
                existing_count += 1
                self.stdout.write(
                    self.style.WARNING(
                        f"  Already exists: {info['name']}"
                    )
                )

        self.stdout.write("")
        self.stdout.write(
            self.style.SUCCESS(
                f"Done! Created: {created_count}, "
                f"Already existing: {existing_count}, "
                f"Total: {created_count + existing_count}"
            )
        )
