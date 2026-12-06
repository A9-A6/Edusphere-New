
from django.contrib import admin
from .models import Vote, Report


@admin.register(Vote)
class VoteAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'user',
        'material',
        'vote_type',
        'created_at',
        'updated_at',
    )

    list_filter = (
        'vote_type',
        'created_at',
        'updated_at',
    )

    search_fields = (
        'user__username',
        'user__email',
        'material__title',
    )

    readonly_fields = (
        'created_at',
        'updated_at',
    )

    ordering = ('-created_at',)


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'user',
        'material',
        'reason',
        'status',
        'created_at',
    )

    list_filter = (
        'status',
        'created_at',
    )

    search_fields = (
        'user__username',
        'user__email',
        'material__title',
        'reason',
        'description',
    )

    readonly_fields = (
        'created_at',
    )

    list_editable = (
        'status',
    )

    ordering = ('-created_at',)

    date_hierarchy = 'created_at'
