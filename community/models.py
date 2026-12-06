
from django.conf import settings
from django.db import models
from django.db.models import Q
from universities.models import University
from subjects.models import Subject


class Question(models.Model):

    STATUS_CHOICES = [
        ('OPEN', 'Open'),
        ('SOLVED', 'Solved'),
        ('CLOSED', 'Closed'),
    ]

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='community_questions'
    )

    university = models.ForeignKey(
        University,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='community_questions'
    )

    subject = models.ForeignKey(
        Subject,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='community_questions'
    )

    title = models.CharField(max_length=250)
    content = models.TextField()
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='OPEN'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'community_questions'
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class Answer(models.Model):

    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name='answers'
    )

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='community_answers'
    )

    content = models.TextField()
    is_accepted = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'community_answers'
        ordering = ['created_at']

    def __str__(self):
        return f"Answer to: {self.question.title}"


class HelpfulVote(models.Model):

    answer = models.ForeignKey(
        Answer,
        on_delete=models.CASCADE,
        related_name='helpful_votes'
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='community_votes'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'community_helpful_votes'
        constraints = [
            models.UniqueConstraint(
                fields=['answer', 'user'],
                name='unique_helpful_vote_per_user'
            )
        ]


class Report(models.Model):

    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('REVIEWED', 'Reviewed'),
        ('DISMISSED', 'Dismissed'),
    ]

    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='reports'
    )

    answer = models.ForeignKey(
        Answer,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='reports'
    )

    reporter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='community_reports'
    )

    reason = models.CharField(max_length=200)
    details = models.TextField(blank=True)

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='PENDING'
    )

    moderator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_community_reports'
    )

    moderator_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'community_reports'
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(question__isnull=False, answer__isnull=True) |
                    Q(question__isnull=True, answer__isnull=False)
                ),
                name='report_has_one_target'
            )
        ]

    def __str__(self):
        return f"Report #{self.pk} - {self.status}"

