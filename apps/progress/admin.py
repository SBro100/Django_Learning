from django.contrib import admin

from .models import ActivityLog, UserProgress


@admin.register(UserProgress)
class UserProgressAdmin(admin.ModelAdmin):
    list_display = (
        'user', 'module', 'status', 'started_at',
        'completed_at', 'time_spent',
    )
    list_filter = ('status',)
    search_fields = ('user__username', 'module__title')
    readonly_fields = ('started_at', 'completed_at')


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'activity_type', 'module', 'created_at')
    list_filter = ('activity_type', 'created_at')
    search_fields = ('user__username',)
    readonly_fields = ('user', 'activity_type', 'module', 'details', 'created_at')
    date_hierarchy = 'created_at'
