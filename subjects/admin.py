
from django.contrib import admin
from .models import Subject


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'name',
        'code',
        'university',
        'semester',
        'is_active',
        'created_at',
    )

    list_filter = (
        'university',
        'semester',
        'is_active',
    )

    search_fields = (
        'name',
        'code',
        'description',
        'university__name',
    )

    ordering = ('name',)

    readonly_fields = ('created_at',)

