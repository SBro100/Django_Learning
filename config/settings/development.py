"""
Development settings for Django Learning Dashboard.
"""

from .base import *  # noqa: F401, F403

DEBUG = True

# Use SQLite for development (no PostgreSQL dependency needed)
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Use local memory cache for development (no Redis dependency needed)
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': 'django-learning-dashboard',
    }
}

# Email backend for development
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# Logging - more verbose in development
LOGGING['loggers']['apps']['level'] = 'DEBUG'  # noqa: F405
