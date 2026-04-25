from django.contrib import admin

from .models import Badge, LeaderboardEntry, UserBadge


class UserBadgeInline(admin.TabularInline):
    model = UserBadge
    extra = 0
    readonly_fields = ('user', 'earned_at')


@admin.register(Badge)
class BadgeAdmin(admin.ModelAdmin):
    list_display = ('name', 'badge_type', 'points')
    list_filter = ('badge_type',)
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    inlines = [UserBadgeInline]


@admin.register(UserBadge)
class UserBadgeAdmin(admin.ModelAdmin):
    list_display = ('user', 'badge', 'earned_at')
    list_filter = ('badge', 'earned_at')
    search_fields = ('user__username', 'badge__name')
    readonly_fields = ('earned_at',)


@admin.register(LeaderboardEntry)
class LeaderboardEntryAdmin(admin.ModelAdmin):
    list_display = (
        'rank', 'user', 'total_points', 'modules_completed', 'last_updated',
    )
    list_filter = ('rank',)
    search_fields = ('user__username',)
    readonly_fields = ('last_updated',)
    actions = ['recalculate_ranks']

    @admin.action(description='Recalculate ranks by total points')
    def recalculate_ranks(self, request, queryset):
        from apps.achievements.leaderboard import recalculate_all_ranks

        count = recalculate_all_ranks()
        self.message_user(request, f'Recalculated {count} ranks successfully.')
