
from django.contrib import admin
from .models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'user',
        'university',
        'role',
        'preferred_language',
        'student_id',
        'created_at',
    )

    list_filter = (
        'role',
        'preferred_language',
        'university',
        'created_at',
    )

    search_fields = (
        'user__username',
        'user__email',
        'user__first_name',
        'user__last_name',
        'student_id',
        'university__name',
    )

    readonly_fields = (
        'created_at',
    )

    ordering = ('-created_at',)

    fieldsets = (
        ('User Information', {
            'fields': ('user', 'university', 'student_id')
        }),
        ('Account Settings', {
            'fields': ('role', 'preferred_language')
        }),
        ('Additional Information', {
            'fields': ('bio', 'created_at')
        }),
    )

