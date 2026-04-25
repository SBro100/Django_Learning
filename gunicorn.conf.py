"""
Gunicorn configuration for Django Learning Dashboard.

Usage:
    gunicorn config.wsgi:application --config gunicorn.conf.py
"""

import multiprocessing
import os

# ---------------------------------------------------------------------------
# Server socket
# ---------------------------------------------------------------------------
bind = "0.0.0.0:8000"

# ---------------------------------------------------------------------------
# Workers
# ---------------------------------------------------------------------------
workers = int(os.environ.get("WEB_CONCURRENCY", multiprocessing.cpu_count() * 2 + 1))
worker_class = os.environ.get("GUNICORN_WORKER_CLASS", "sync")
timeout = 120
graceful_timeout = 30
keepalive = 5

# ---------------------------------------------------------------------------
# Worker recycling (memory leak prevention)
# ---------------------------------------------------------------------------
max_requests = 1000
max_requests_jitter = 50

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
accesslog = "-"
errorlog = "-"
loglevel = os.environ.get("LOG_LEVEL", "info")

# ---------------------------------------------------------------------------
# Performance
# ---------------------------------------------------------------------------
preload_app = False  # Set to False to avoid issues with Django signals

# ---------------------------------------------------------------------------
# Proxy / forwarded headers (trust nginx X-Forwarded-*)
# ---------------------------------------------------------------------------
forwarded_allow_ips = "*"
