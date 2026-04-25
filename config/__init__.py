"""
Config package for Django Learning Dashboard.

Import the Celery app so it is loaded when Django starts.
"""

try:
    from .celery import app as celery_app

    __all__ = ('celery_app',)
except ImportError:
    # Celery is not installed (e.g. local dev without Redis/Celery).
    # The project can still run without async task support.
    pass
