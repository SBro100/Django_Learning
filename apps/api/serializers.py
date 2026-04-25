"""Serializers for the Learning Dashboard REST API."""

from rest_framework import serializers

from apps.core.models import Category, Module, ModuleContent
from apps.progress.models import UserProgress, ActivityLog
from apps.achievements.models import Badge, UserBadge, LeaderboardEntry


class CategorySerializer(serializers.ModelSerializer):
    """Serializer for Category model."""

    class Meta:
        model = Category
        fields = '__all__'


class ModuleContentSerializer(serializers.ModelSerializer):
    """Serializer for ModuleContent model."""

    class Meta:
        model = ModuleContent
        fields = ['id', 'title', 'content_type', 'content', 'code_snippet', 'order']


class ModuleListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for module list views."""

    category_name = serializers.CharField(source='category.name', read_only=True)

    class Meta:
        model = Module
        fields = [
            'id', 'slug', 'title', 'description',
            'category_name', 'difficulty', 'estimated_time', 'is_published',
        ]


class ModuleDetailSerializer(ModuleListSerializer):
    """Extended serializer for module detail views."""

    contents = ModuleContentSerializer(many=True, read_only=True)
    prerequisites_list = serializers.SerializerMethodField()
    category = CategorySerializer(read_only=True)

    class Meta(ModuleListSerializer.Meta):
        fields = ModuleListSerializer.Meta.fields + [
            'contents', 'prerequisites_list', 'category',
            'created_at', 'updated_at',
        ]

    def get_prerequisites_list(self, obj):
        return list(obj.prerequisites.values('slug', 'title'))


class UserProgressSerializer(serializers.ModelSerializer):
    """Serializer for UserProgress model."""

    module = serializers.SlugRelatedField(
        slug_field='slug',
        queryset=Module.objects.filter(is_published=True),
    )
    module_title = serializers.CharField(source='module.title', read_only=True)

    class Meta:
        model = UserProgress
        fields = [
            'id', 'module', 'module_title', 'status',
            'started_at', 'completed_at', 'time_spent',
        ]
        read_only_fields = ['started_at', 'completed_at', 'time_spent']


class ActivityLogSerializer(serializers.ModelSerializer):
    """Serializer for ActivityLog model."""

    module_title = serializers.CharField(
        source='module.title', read_only=True, allow_null=True,
    )

    class Meta:
        model = ActivityLog
        fields = ['id', 'activity_type', 'module_title', 'details', 'created_at']
        read_only_fields = fields


class ProgressSummarySerializer(serializers.Serializer):
    """Serializer for the progress summary endpoint."""

    total_modules = serializers.IntegerField()
    completed = serializers.IntegerField()
    in_progress = serializers.IntegerField()
    completion_percentage = serializers.FloatField()
    total_time_minutes = serializers.IntegerField()


class BadgeSerializer(serializers.ModelSerializer):
    """Serializer for Badge model."""

    class Meta:
        model = Badge
        fields = '__all__'


class UserBadgeSerializer(serializers.ModelSerializer):
    """Serializer for UserBadge model."""

    badge = BadgeSerializer(read_only=True)

    class Meta:
        model = UserBadge
        fields = ['id', 'badge', 'earned_at']


class LeaderboardEntrySerializer(serializers.ModelSerializer):
    """Serializer for LeaderboardEntry model."""

    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = LeaderboardEntry
        fields = ['id', 'username', 'total_points', 'modules_completed', 'rank', 'last_updated']
