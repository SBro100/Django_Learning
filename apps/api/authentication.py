"""
Authentication classes for the Learning Dashboard API.

SessionAuthentication is the default backend (configured in
``config/settings/base.py`` under ``REST_FRAMEWORK``).  This module
provides a CSRF-exempt variant for non-browser API consumers (e.g.
curl, Postman, mobile clients) that still rely on session cookies.
"""

from rest_framework.authentication import SessionAuthentication


class CsrfExemptSessionAuthentication(SessionAuthentication):
    """
    SessionAuthentication subclass that skips CSRF enforcement.

    Useful for API clients that authenticate via session cookies but
    are not browsers (so they don't carry a CSRF token).  Apply to
    individual views or viewsets as needed — the global default
    remains the standard SessionAuthentication with CSRF checks.
    """

    def enforce_csrf(self, request):
        # Skip the CSRF check performed by the parent class.
        return
