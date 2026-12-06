
from django.contrib import admin
from .models import Material, Category


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'name',
        'description',
    )

    search_fields = (
        'name',
        'description',
    )

    ordering = ('name',)


@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'title',
        'material_type',
        'subject',
        'category',
        'language',
        'uploaded_by',
        'is_approved',
        'downloads',
        'created_at',
    )

    list_filter = (
        'material_type',
        'language',
        'is_approved',
        'category',
        'subject__university',
        'subject',
        'created_at',
    )

    search_fields = (
        'title',
        'description',
        'content',
        'subject__name',
        'subject__university__name',
        'uploaded_by__username',
    )

    readonly_fields = (
        'downloads',
        'created_at',
    )

    list_editable = (
        'is_approved',
    )

    date_hierarchy = 'created_at'

    ordering = ('-created_at',)
