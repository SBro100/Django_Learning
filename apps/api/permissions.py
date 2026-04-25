"""
Custom permission classes for the Learning Dashboard API.

Most endpoints are publicly readable (modules, categories, leaderboard).
Write operations on progress and achievements require authentication,
and users can only modify their own data.
"""

from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsAuthenticatedOrReadOnly(BasePermission):
    """
    Allow unrestricted access for GET, HEAD, and OPTIONS requests.
    Require authentication for any write operation (POST, PUT, PATCH, DELETE).
    """

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return request.user and request.user.is_authenticated


class IsOwnerOrReadOnly(BasePermission):
    """
    Object-level permission for progress and achievement endpoints.

    Read access is allowed for any request. Write access is restricted
    to the owner of the object — determined by a ``user`` attribute
    on the model instance.
    """

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        return obj.user == request.user
