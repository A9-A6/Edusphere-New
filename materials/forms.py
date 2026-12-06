
from django import forms
from .models import Material, Category
from subjects.models import Subject


class MaterialUploadForm(forms.ModelForm):

    class Meta:
        model = Material
        fields = [
            'title',
            'description',
            'file',
            'language',
            'subject',
            'category',
        ]

        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter material title',
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Describe this material',
                'rows': 4,
            }),

            'file': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'accept': '.pdf,application/pdf',
            }),

            'language': forms.Select(attrs={
                'class': 'form-control',
            }),

            'subject': forms.Select(attrs={
                'class': 'form-control',
            }),

            'category': forms.Select(attrs={
                'class': 'form-control',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['subject'].queryset = (
            Subject.objects
            .filter(is_active=True, university__is_active=True)
            .select_related('university')
            .order_by('university__name', 'name')
        )

        self.fields['category'].queryset = (
            Category.objects.order_by('name')
        )

        self.fields['category'].required = False

    def clean_file(self):
        uploaded_file = self.cleaned_data.get('file')

        if not uploaded_file:
            raise forms.ValidationError('Please select a PDF file.')
        if uploaded_file.size == 0:
            raise forms.ValidationError(
              'Empty files are not allowed.'
            )

        if not uploaded_file.name.lower().endswith('.pdf'):
            raise forms.ValidationError('Only PDF files are allowed.')

        if uploaded_file.size > 20 * 1024 * 1024:
            raise forms.ValidationError(
                'File size must not exceed 20 MB.'
            )

        file_signature = uploaded_file.read(5)
        uploaded_file.seek(0)

        if file_signature != b'%PDF-':
            raise forms.ValidationError(
                'The uploaded file is not a valid PDF.'
            )

        return uploaded_file
class MarkdownNoteForm(forms.ModelForm):

    class Meta:
        model = Material
        fields = [
            'title',
            'description',
            'content',
            'language',
            'subject',
            'category',
        ]

        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter note title',
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Describe this note',
                'rows': 3,
            }),

            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Write your Markdown content here...',
                'rows': 15,
            }),

            'language': forms.Select(attrs={
                'class': 'form-control',
            }),

            'subject': forms.Select(attrs={
                'class': 'form-control',
            }),

            'category': forms.Select(attrs={
                'class': 'form-control',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['subject'].queryset = (
            Subject.objects
            .filter(is_active=True, university__is_active=True)
            .select_related('university')
            .order_by('university__name', 'name')
        )

        self.fields['category'].queryset = (
            Category.objects.order_by('name')
        )

        self.fields['category'].required = False

    def clean_content(self):
        content = self.cleaned_data.get('content', '').strip()

        if not content:
            raise forms.ValidationError(
                'Markdown content cannot be empty.'
            )

        return content