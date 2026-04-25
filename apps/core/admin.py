from django.contrib import admin

from .models import Category, Module, ModuleContent


class ModuleContentInline(admin.TabularInline):
    model = ModuleContent
    extra = 1
    fields = ('title', 'content_type', 'order', 'content', 'code_snippet')


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'order', 'module_count')
    list_editable = ('order',)
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}

    @admin.display(description='Modules')
    def module_count(self, obj):
        return obj.modules.count()


@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    list_display = (
        'title', 'category', 'difficulty', 'order',
        'estimated_time', 'is_published', 'created_at',
    )
    list_filter = ('difficulty', 'category', 'is_published')
    search_fields = ('title', 'description')
    list_editable = ('order', 'is_published')
    prepopulated_fields = {'slug': ('title',)}
    filter_horizontal = ('prerequisites',)
    inlines = [ModuleContentInline]
    actions = ['publish_modules', 'unpublish_modules']

    @admin.action(description='Publish selected modules')
    def publish_modules(self, request, queryset):
        updated = queryset.update(is_published=True)
        self.message_user(request, f'{updated} module(s) published.')

    @admin.action(description='Unpublish selected modules')
    def unpublish_modules(self, request, queryset):
        updated = queryset.update(is_published=False)
        self.message_user(request, f'{updated} module(s) unpublished.')
