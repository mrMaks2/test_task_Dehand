from django.contrib import admin
from .models import Task, Category

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'color', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name', 'description']
    ordering = ['name']

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'status', 'priority', 'due_date', 'created_at']
    list_filter = ['status', 'priority', 'created_at', 'due_date', 'category']
    search_fields = ['title', 'description', 'user__username']
    list_editable = ['status', 'priority']
    readonly_fields = ['created_at', 'updated_at', 'id']
    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'description', 'user', 'category')
        }),
        ('Статус и приоритет', {
            'fields': ('status', 'priority')
        }),
        ('Даты', {
            'fields': ('due_date', 'completed_at', 'created_at', 'updated_at')
        }),
        ('Системная информация', {
            'fields': ('id',),
            'classes': ('collapse',)
        }),
    )