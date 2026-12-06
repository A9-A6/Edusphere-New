
from django.contrib import admin
from .models import Question, Answer, HelpfulVote, Report


class AnswerInline(admin.TabularInline):
    model = Answer
    extra = 0


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'author',
        'university',
        'subject',
        'status',
        'created_at',
    )
    list_filter = ('status', 'university', 'subject', 'created_at')
    search_fields = ('title', 'content', 'author__username')
    inlines = [AnswerInline]


@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    list_display = ('question', 'author', 'is_accepted', 'created_at')
    list_filter = ('is_accepted', 'created_at')
    search_fields = ('content', 'author__username')


@admin.register(HelpfulVote)
class HelpfulVoteAdmin(admin.ModelAdmin):
    list_display = ('answer', 'user', 'created_at')
    search_fields = ('user__username',)


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'reporter',
        'reason',
        'status',
        'moderator',
        'created_at',
    )
    list_filter = ('status', 'created_at')
    search_fields = ('reason', 'details', 'reporter__username')

