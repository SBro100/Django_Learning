from datetime import timedelta

from django.conf import settings
from django.db import models
from django.utils import timezone


class Badge(models.Model):
    """Achievement badges."""
    BADGE_TYPE_CHOICES = [
        ('module_completion', 'Module Completion'),
        ('level_completion', 'Level Completion'),
        ('streak', 'Learning Streak'),
        ('special', 'Special Achievement'),
    ]

    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    icon = models.CharField(max_length=100)
    badge_type = models.CharField(max_length=20, choices=BADGE_TYPE_CHOICES)
    criteria = models.JSONField(help_text='Criteria to earn this badge')
    points = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.name

    def check_criteria(self, user):
        """Check if user meets badge criteria.

        Returns True if the user satisfies this badge's criteria.
        """
        from apps.core.models import Module
        from apps.progress.models import ActivityLog, UserProgress

        checker = {
            'module_completion': self._check_module_completion,
            'level_completion': self._check_level_completion,
            'streak': self._check_streak,
            'special': self._check_special,
        }.get(self.badge_type)

        if checker is None:
            return False
        return checker(user)
    
    def _check_criteria_with_data(self, user, precomputed_data):
        """Check badge criteria using precomputed data to avoid N+1 queries."""
        checker = {
            'module_completion': self._check_module_completion_with_data,
            'level_completion': self._check_level_completion_with_data,
            'streak': self._check_streak,  # Streak still needs fresh data
            'special': self._check_special_with_data,
        }.get(self.badge_type)

        if checker is None:
            return False
        return checker(user, precomputed_data)

    # ── Private criteria helpers ─────────────────────────────────

    def _check_module_completion(self, user):
        from apps.core.models import Module
        from apps.progress.models import UserProgress

        completed = UserProgress.objects.filter(
            user=user, status='completed',
        ).count()
        required = self.criteria.get('modules_completed')

        if required == 'all':
            total = Module.objects.filter(is_published=True).count()
            return total > 0 and completed >= total
        return completed >= int(required)

    def _check_level_completion(self, user):
        from apps.core.models import Module
        from apps.progress.models import UserProgress

        difficulty = self.criteria.get('difficulty')
        total = Module.objects.filter(
            is_published=True, difficulty=difficulty,
        ).count()
        if total == 0:
            return False
        completed = UserProgress.objects.filter(
            user=user, status='completed',
            module__difficulty=difficulty,
            module__is_published=True,
        ).count()
        return completed >= total

    def _check_streak(self, user):
        from apps.progress.models import ActivityLog

        required_days = int(self.criteria.get('streak_days', 0))
        if required_days <= 0:
            return False

        today = timezone.localdate()
        dates = (
            ActivityLog.objects.filter(user=user)
            .values_list('created_at__date', flat=True)
            .distinct()
            .order_by('-created_at__date')
        )
        # Count consecutive days backwards from today
        streak = 0
        expected = today
        for d in dates:
            if d == expected:
                streak += 1
                expected -= timedelta(days=1)
            elif d < expected:
                break  # gap found
        return streak >= required_days

    def _check_special(self, user):
        if 'code_executions' in self.criteria:
            from apps.code_executor.models import CodeExecution
            count = CodeExecution.objects.filter(user=user).count()
            return count >= int(self.criteria['code_executions'])

        if self.criteria.get('explored_all_levels'):
            from apps.progress.models import UserProgress
            levels = (
                UserProgress.objects.filter(user=user)
                .values_list('module__difficulty', flat=True)
                .distinct()
            )
            return set(levels) >= {'beginner', 'intermediate', 'advanced'}

        return False
    
    # Optimized methods using precomputed data
    def _check_module_completion_with_data(self, user, data):
        completed = data['completed_modules_count']
        required = self.criteria.get('modules_completed')
        
        if required == 'all':
            total = data['total_modules_count']
            return total > 0 and completed >= total
        return completed >= int(required)
    
    def _check_level_completion_with_data(self, user, data):
        difficulty = self.criteria.get('difficulty')
        total = data['difficulty_counts'].get(difficulty, 0)
        if total == 0:
            return False
        
        completed = data['completed_by_difficulty'].get(difficulty, 0)
        return completed >= total
    
    def _check_special_with_data(self, user, data):
        if 'code_executions' in self.criteria:
            count = data['code_executions_count']
            return count >= int(self.criteria['code_executions'])
        
        if self.criteria.get('explored_all_levels'):
            # We still need to check this fresh as it's less common
            from apps.progress.models import UserProgress
            levels = (
                UserProgress.objects.filter(user=user)
                .values_list('module__difficulty', flat=True)
                .distinct()
            )
            return set(levels) >= {'beginner', 'intermediate', 'advanced'}
        
        return False


class UserBadge(models.Model):
    """Badges earned by users."""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE
    )
    badge = models.ForeignKey(Badge, on_delete=models.CASCADE)
    earned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'badge']
        indexes = [
            models.Index(fields=['user', 'earned_at']),
            models.Index(fields=['earned_at']),
        ]

    def __str__(self):
        return f'{self.user} - {self.badge.name}'


class LeaderboardEntry(models.Model):
    """Leaderboard ranking."""
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE
    )
    total_points = models.PositiveIntegerField(default=0)
    modules_completed = models.PositiveIntegerField(default=0)
    rank = models.PositiveIntegerField(default=0)
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=['total_points']),
            models.Index(fields=['rank']),
        ]

    def __str__(self):
        return f'#{self.rank} - {self.user}'


def check_and_award_badges(user):
    """Check all badges and award any the user has newly earned.

    Returns a list of newly awarded ``Badge`` instances.
    """
    from apps.progress.activity import BADGE_EARNED, log_activity

    # Prefetch user's badges and progress data to avoid N+1 queries
    already_earned = set(
        UserBadge.objects.filter(user=user).values_list('badge_id', flat=True)
    )
    
    # Prefetch user progress data once
    from apps.progress.models import UserProgress
    user_progress = UserProgress.objects.filter(user=user, status='completed')
    completed_modules_count = user_progress.count()
    
    # Prefetch module data
    from apps.core.models import Module
    all_modules = Module.objects.filter(is_published=True)
    total_modules_count = all_modules.count()
    
    # Get difficulty counts
    difficulty_counts = {}
    for difficulty in ['beginner', 'intermediate', 'advanced']:
        difficulty_counts[difficulty] = all_modules.filter(difficulty=difficulty).count()
    
    # Prefetch code executions count
    from apps.code_executor.models import CodeExecution
    code_executions_count = CodeExecution.objects.filter(user=user).count()
    
    # Prefetch user's completed modules by difficulty
    completed_by_difficulty = {}
    for difficulty in ['beginner', 'intermediate', 'advanced']:
        completed_by_difficulty[difficulty] = UserProgress.objects.filter(
            user=user, status='completed',
            module__difficulty=difficulty,
            module__is_published=True,
        ).count()
    
    newly_awarded = []

    for badge in Badge.objects.all():
        if badge.pk in already_earned:
            continue
        
        # Pass precomputed data to check_criteria
        if badge._check_criteria_with_data(user, {
            'completed_modules_count': completed_modules_count,
            'total_modules_count': total_modules_count,
            'difficulty_counts': difficulty_counts,
            'completed_by_difficulty': completed_by_difficulty,
            'code_executions_count': code_executions_count,
        }):
            UserBadge.objects.create(user=user, badge=badge)
            log_activity(
                user,
                BADGE_EARNED,
                details={'badge': badge.name, 'badge_slug': badge.slug},
            )
            newly_awarded.append(badge)

    return newly_awarded
