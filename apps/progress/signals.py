from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone

from apps.progress.models import ActivityLog, UserProgress


@receiver(post_save, sender=UserProgress)
def handle_user_progress_change(sender, instance, created, **kwargs):
    """Handle UserProgress creation and status changes."""
    if created:
        ActivityLog.objects.create(
            user=instance.user,
            activity_type='module_accessed',
            module=instance.module,
            details={'status': instance.status},
        )
        return

    # Status changed to 'completed'
    if instance.status == 'completed' and not instance.completed_at:
        instance.completed_at = timezone.now()
        # Use update() to avoid re-triggering the signal
        UserProgress.objects.filter(pk=instance.pk).update(
            completed_at=instance.completed_at
        )
        ActivityLog.objects.create(
            user=instance.user,
            activity_type='module_completed',
            module=instance.module,
            details={'status': instance.status},
        )

    # Status changed to 'in_progress' and never started before
    elif instance.status == 'in_progress' and instance.started_at is None:
        instance.started_at = timezone.now()
        UserProgress.objects.filter(pk=instance.pk).update(
            started_at=instance.started_at
        )
        ActivityLog.objects.create(
            user=instance.user,
            activity_type='module_started',
            module=instance.module,
            details={'status': instance.status},
        )
