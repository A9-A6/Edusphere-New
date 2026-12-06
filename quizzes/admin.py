
from django.contrib import admin
from .models import Quiz, Question, Answer, QuizResult


class AnswerInline(admin.TabularInline):
    model = Answer
    extra = 2
    fields = ('answer_text', 'answer_text_en', 'is_correct')

class QuestionInline(admin.TabularInline):
    model = Question
    extra = 1


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'title',
        'subject',
        'time_limit',
        'passing_score',
        'is_active',
        'created_at',
    )

    list_filter = (
        'is_active',
        'subject',
        'created_at',
    )

    search_fields = (
        'title',
        'title_en',
        'description',
        'description_en',
        'subject__name',
    )

    readonly_fields = ('created_at',)
    ordering = ('-created_at',)
    inlines = [QuestionInline]


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'quiz',
        'order',
        'points',
    )

    list_filter = ('quiz',)

    search_fields = (
        'question_text',
        'question_text_en',
        'quiz__title',
    )

    ordering = ('quiz', 'order')
    inlines = [AnswerInline]


@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'question',
        'answer_text',
        'is_correct',
    )

    list_filter = ('is_correct',)

    search_fields = (
        'answer_text',
        'answer_text_en',
        'question__question_text',
    )


@admin.register(QuizResult)
class QuizResultAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'user',
        'quiz',
        'score',
        'total_questions',
        'correct_answers',
        'completed_at',
    )

    list_filter = ('quiz', 'completed_at')

    search_fields = (
        'user__username',
        'user__email',
        'quiz__title',
    )

    readonly_fields = (
        'user',
        'quiz',
        'score',
        'total_questions',
        'correct_answers',
        'completed_at',
    )

    ordering = ('-completed_at',)


