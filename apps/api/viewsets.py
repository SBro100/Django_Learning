"""ViewSets for the Learning Dashboard REST API."""

from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiParameter

from apps.core.models import Category, Module
from .serializers import (
    CategorySerializer,
    ModuleContentSerializer,
    ModuleDetailSerializer,
    ModuleListSerializer,
)


@extend_schema_view(
    list=extend_schema(summary='List categories', tags=['Categories']),
    retrieve=extend_schema(summary='Retrieve a category', tags=['Categories']),
)
class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    """Read-only viewset for categories."""

    queryset = Category.objects.order_by('order')
    serializer_class = CategorySerializer


@extend_schema_view(
    list=extend_schema(summary='List published modules', tags=['Modules']),
    retrieve=extend_schema(summary='Retrieve module details', tags=['Modules']),
)
class ModuleViewSet(viewsets.ReadOnlyModelViewSet):
    """Read-only viewset for published modules."""

    queryset = (
        Module.objects
        .filter(is_published=True)
        .select_related('category')
        .prefetch_related('contents', 'prerequisites')
    )
    lookup_field = 'slug'
    filterset_fields = ['difficulty', 'category__slug']
    search_fields = ['title', 'description']
    ordering_fields = ['order', 'difficulty', 'estimated_time', 'created_at']

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return ModuleDetailSerializer
        return ModuleListSerializer

    @extend_schema(summary='Get module content sections', tags=['Modules'])
    @action(detail=True, methods=['get'])
    def content(self, request, slug=None):
        """Return the content sections for a specific module."""
        module = self.get_object()
        serializer = ModuleContentSerializer(module.contents.all(), many=True)
        return Response(serializer.data)


from rest_framework.permissions import IsAuthenticated

from apps.core.models import Module as _Module
from apps.progress.models import UserProgress, ActivityLog
from .serializers import (
    ActivityLogSerializer,
    ProgressSummarySerializer,
    UserProgressSerializer,
)


@extend_schema_view(
    list=extend_schema(summary='List user progress', tags=['Progress']),
    retrieve=extend_schema(summary='Retrieve progress entry', tags=['Progress']),
    create=extend_schema(summary='Create progress entry', tags=['Progress']),
    update=extend_schema(summary='Update progress entry', tags=['Progress']),
    partial_update=extend_schema(summary='Partially update progress', tags=['Progress']),
    destroy=extend_schema(summary='Delete progress entry', tags=['Progress']),
)
class UserProgressViewSet(viewsets.ModelViewSet):
    """ViewSet for user progress tracking."""

    serializer_class = UserProgressSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['status']
    ordering_fields = ['started_at', 'completed_at']

    def get_queryset(self):
        return (
            UserProgress.objects
            .filter(user=self.request.user)
            .select_related('module')
        )

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @extend_schema(summary='Get progress summary', tags=['Progress'])
    @action(detail=False, methods=['get'])
    def summary(self, request):
        """Return an aggregated progress summary for the authenticated user."""
        progress_qs = UserProgress.objects.filter(user=request.user)

        total_modules = _Module.objects.filter(is_published=True).count()
        completed = progress_qs.filter(status='completed').count()
        in_progress = progress_qs.filter(status='in_progress').count()
        total_time = sum(p.time_spent for p in progress_qs)

        data = {
            'total_modules': total_modules,
            'completed': completed,
            'in_progress': in_progress,
            'completion_percentage': (
                round(completed / total_modules * 100, 1)
                if total_modules > 0
                else 0.0
            ),
            'total_time_minutes': total_time // 60,
        }

        serializer = ProgressSummarySerializer(data)
        return Response(serializer.data)


@extend_schema_view(
    list=extend_schema(summary='List activity logs', tags=['Activity']),
    retrieve=extend_schema(summary='Retrieve activity log entry', tags=['Activity']),
)
class ActivityLogViewSet(viewsets.ReadOnlyModelViewSet):
    """Read-only viewset for user activity logs."""

    serializer_class = ActivityLogSerializer
    permission_classes = [IsAuthenticated]
    ordering = ['-created_at']

    def get_queryset(self):
        return (
            ActivityLog.objects
            .filter(user=self.request.user)
            .select_related('module')
        )


from apps.achievements.models import Badge, UserBadge, LeaderboardEntry
from .serializers import (
    BadgeSerializer,
    LeaderboardEntrySerializer,
    UserBadgeSerializer,
)


@extend_schema_view(
    list=extend_schema(summary='List all badges', tags=['Achievements']),
    retrieve=extend_schema(summary='Retrieve a badge', tags=['Achievements']),
)
class BadgeViewSet(viewsets.ReadOnlyModelViewSet):
    """Read-only viewset for badges."""

    queryset = Badge.objects.all()
    serializer_class = BadgeSerializer
    lookup_field = 'slug'
    filterset_fields = ['badge_type']


@extend_schema_view(
    list=extend_schema(summary='List earned badges', tags=['Achievements']),
    retrieve=extend_schema(summary='Retrieve earned badge', tags=['Achievements']),
)
class UserBadgeViewSet(viewsets.ReadOnlyModelViewSet):
    """Read-only viewset for user badges (authenticated user only)."""

    serializer_class = UserBadgeSerializer
    permission_classes = [IsAuthenticated]
    ordering = ['-earned_at']

    def get_queryset(self):
        return (
            UserBadge.objects
            .filter(user=self.request.user)
            .select_related('badge')
        )


@extend_schema_view(
    list=extend_schema(summary='List leaderboard entries', tags=['Leaderboard']),
    retrieve=extend_schema(summary='Retrieve leaderboard entry', tags=['Leaderboard']),
)
class LeaderboardViewSet(viewsets.ReadOnlyModelViewSet):
    """Read-only viewset for the public leaderboard."""

    queryset = LeaderboardEntry.objects.select_related('user').order_by('rank')
    serializer_class = LeaderboardEntrySerializer


from django.db.models import Q
from rest_framework.views import APIView


class SearchView(APIView):
    """Dedicated search endpoint for published modules."""

    @extend_schema(
        summary='Search modules',
        tags=['Search'],
        parameters=[
            OpenApiParameter(name='q', description='Search query', required=True, type=str),
            OpenApiParameter(name='difficulty', description='Filter by difficulty level', required=False, type=str),
        ],
    )
    def get(self, request):
        query = request.query_params.get('q', '').strip()

        if not query:
            return Response({
                'query': '',
                'count': 0,
                'results': [],
                'message': 'Please provide a search term using the ?q= parameter.',
            })

        modules = Module.objects.filter(
            is_published=True,
        ).filter(
            Q(title__icontains=query)
            | Q(description__icontains=query)
            | Q(category__name__icontains=query)
        ).select_related('category')

        # Optional difficulty filter
        difficulty = request.query_params.get('difficulty')
        if difficulty:
            modules = modules.filter(difficulty=difficulty)

        serializer = ModuleListSerializer(modules, many=True)

        return Response({
            'query': query,
            'count': modules.count(),
            'results': serializer.data,
        })
