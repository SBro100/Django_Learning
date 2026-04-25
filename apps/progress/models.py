from django.conf import settings
from django.db import models


class UserProgress(models.Model):
    """Tracks user progress through modules."""
    STATUS_CHOICES = [
        ('not_started', 'Not Started'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE
    )
    module = models.ForeignKey(
        'core.Module', on_delete=models.CASCADE
    )
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default='not_started'
    )
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    time_spent = models.PositiveIntegerField(
        default=0, help_text='Time in seconds'
    )

    class Meta:
        unique_together = ['user', 'module']
        verbose_name_plural = 'User progress'
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['module', 'status']),
        ]

    def __str__(self):
        return f'{self.user} - {self.module} ({self.status})'


class ActivityLog(models.Model):
    """Detailed log of user activities."""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE
    )
    activity_type = models.CharField(max_length=50)
    module = models.ForeignKey(
        'core.Module', on_delete=models.CASCADE, null=True
    )
    details = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['activity_type', 'created_at']),
        ]

    def __str__(self):
        return f'{self.user} - {self.activity_type}'
