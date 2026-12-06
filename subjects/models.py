
from django.db import models
from universities.models import University


class Subject(models.Model):

    university = models.ForeignKey(
        University,
        on_delete=models.CASCADE,
        related_name='subjects'
    )

    # English and Azerbaijani names
    name = models.CharField(max_length=200)
    name_az = models.CharField(max_length=200, blank=True)
    name_en = models.CharField(max_length=200, blank=True)

    code = models.CharField(max_length=50, blank=True)

    # Descriptions in both languages
    description = models.TextField(blank=True)
    description_az = models.TextField(blank=True)
    description_en = models.TextField(blank=True)

    semester = models.PositiveSmallIntegerField(
        null=True,
        blank=True
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def get_name(self, language='en'):
        if language == 'az':
            return self.name_az or self.name
        return self.name_en or self.name

    def get_description(self, language='en'):
        if language == 'az':
            return self.description_az or self.description
        return self.description_en or self.description

    def __str__(self):
        return f"{self.name} - {self.university.short_name or self.university.name}"

    class Meta:
        db_table = 'subjects'
        ordering = ['name']
        constraints = [
            models.UniqueConstraint(
                fields=['university', 'name'],
                name='unique_subject_per_university'
            )
        ]
