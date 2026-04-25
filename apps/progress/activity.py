"""Centralized activity logging helpers.

Other apps should import from here rather than touching
``ActivityLog`` directly — keeps coupling low and the API consistent.

Usage::

    from apps.progress.activity import log_activity, CODE_EXECUTED

    log_activity(request.user, CODE_EXECUTED, details={'status': 'success'})
"""

from apps.progress.models import ActivityLog

# ── Activity type constants ──────────────────────────────────────
MODULE_STARTED = 'module_started'
MODULE_COMPLETED = 'module_completed'
MODULE_ACCESSED = 'module_accessed'
CODE_EXECUTED = 'code_executed'
BADGE_EARNED = 'badge_earned'


def log_activity(user, activity_type, module=None, details=None):
    """Create an ``ActivityLog`` entry.

    Parameters
    ----------
    user : ``settings.AUTH_USER_MODEL`` instance
        The user performing the activity.
    activity_type : str
        One of the constants defined in this module.
    module : ``core.Module`` or ``None``
        The related module, if any.
    details : dict or ``None``
        Arbitrary JSON-serialisable metadata.

    Returns
    -------
    ActivityLog
        The newly created log entry.
    """
    return ActivityLog.objects.create(
        user=user,
        activity_type=activity_type,
        module=module,
        details=details or {},
    )
