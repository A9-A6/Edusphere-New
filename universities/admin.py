
from django.contrib import admin
from .models import University


@admin.register(University)
class UniversityAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'name',
        'short_name',
        'country',
        'city',
        'is_active',
        'created_at',
    )

    list_filter = (
        'country',
        'city',
        'is_active',
    )

    search_fields = (
        'name',
        'short_name',
        'country',
        'city',
    )

    ordering = ('name',)

    readonly_fields = ('created_at',)

