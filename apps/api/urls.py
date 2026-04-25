"""URL configuration for the Learning Dashboard REST API."""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from apps.code_executor.views import ExecuteCodeView
from .viewsets import (
    ActivityLogViewSet,
    BadgeViewSet,
    CategoryViewSet,
    LeaderboardViewSet,
    ModuleViewSet,
    SearchView,
    UserBadgeViewSet,
    UserProgressViewSet,
)

app_name = 'api'

router = DefaultRouter()
router.register('categories', CategoryViewSet)
router.register('modules', ModuleViewSet)
router.register('progress', UserProgressViewSet, basename='progress')
router.register('activity', ActivityLogViewSet, basename='activity')
router.register('badges', BadgeViewSet)
router.register('user-badges', UserBadgeViewSet, basename='user-badges')
router.register('leaderboard', LeaderboardViewSet)

urlpatterns = [
    path('execute/', ExecuteCodeView.as_view(), name='execute_code'),
    path('search/', SearchView.as_view(), name='search'),
    path('', include(router.urls)),
]
