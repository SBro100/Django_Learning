"""
Celery configuration for Django Learning Dashboard.

This module creates the Celery application instance and configures it
to work with Django settings. The app auto-discovers tasks from all
installed Django apps.
"""

import os

from celery import Celery

# Set the default Django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')

app = Celery('config')

# Load config from Django settings, using the CELERY namespace
# so all celery-related settings must be prefixed with CELERY_
app.config_from_object('django.conf:settings', namespace='CELERY')

# Auto-discover tasks from all installed apps
app.autodiscover_tasks()

# Default serializer
app.conf.task_serializer = 'json'
app.conf.result_serializer = 'json'
app.conf.accept_content = ['json']

# Task time limits
app.conf.task_soft_time_limit = 300  # 5 minutes
app.conf.task_time_limit = 600  # 10 minutes

# Reliability: acknowledge tasks after execution, not before
app.conf.task_acks_late = True

# Prefetch one task at a time for fair distribution
app.conf.worker_prefetch_multiplier = 1
