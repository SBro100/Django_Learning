from datetime import timedelta

from django.contrib import admin
from django.utils import timezone

from .models import CodeExecution


@admin.register(CodeExecution)
class CodeExecutionAdmin(admin.ModelAdmin):
    list_display = (
        'user', 'status', 'language', 'execution_time', 'created_at',
    )
    list_filter = ('status', 'language', 'created_at')
    search_fields = ('user__username',)
    readonly_fields = (
        'user', 'code', 'output', 'error_message',
        'execution_time', 'created_at', 'status', 'language',
    )
    date_hierarchy = 'created_at'
    actions = ['clear_old_executions']

    @admin.action(description='Delete executions older than 30 days')
    def clear_old_executions(self, request, queryset):
        cutoff = timezone.now() - timedelta(days=30)
        old = CodeExecution.objects.filter(created_at__lt=cutoff)
        count = old.count()
        old.delete()
        self.message_user(request, f'{count} old execution(s) deleted.')
