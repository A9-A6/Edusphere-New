
from universities.models import University
from subjects.models import Subject

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.http import FileResponse, Http404
from django.core.paginator import Paginator

from .models import Material
from .forms import MaterialUploadForm, MarkdownNoteForm

import markdown
import bleach


def material_list(request):

    materials = (
        Material.objects
        .filter(
            is_approved=True,
            subject__is_active=True,
            subject__university__is_active=True
        )
        .select_related(
            'subject',
            'subject__university',
            'category',
            'uploaded_by'
        )
    )

    # Search
    search_query = request.GET.get('q', '').strip()

    # Website language from session
    site_language = request.session.get('site_language', 'en')

    # Language filter
    language = request.GET.get('language', '').strip().upper()

    if language not in ['AZ', 'EN']:
        language = 'AZ' if site_language == 'az' else 'EN'

    # University and subject filters
    university_id = request.GET.get('university', '').strip()
    subject_id = request.GET.get('subject', '').strip()

    # Search filter
    if search_query:
        materials = materials.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(content__icontains=search_query) |
            Q(subject__name__icontains=search_query) |
            Q(subject__name_az__icontains=search_query) |
            Q(subject__name_en__icontains=search_query) |
            Q(subject__university__name__icontains=search_query)
        )

    # Always apply selected language filter
    materials = materials.filter(language=language)

    # University filter
    if university_id.isdigit():
        materials = materials.filter(
            subject__university_id=int(university_id)
        )

    # Subject filter
    if subject_id.isdigit():
        materials = materials.filter(
            subject_id=int(subject_id)
        )

    # Ordering
    materials = materials.order_by('-created_at')

    # Pagination
    paginator = Paginator(materials, 10)

    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'materials': page_obj,
        'page_obj': page_obj,
        'search_query': search_query,
        'selected_language': language,
        'selected_university': university_id,
        'selected_subject': subject_id,
        'site_language': site_language,

        'universities': University.objects.filter(
            is_active=True
        ).order_by('name'),

        'subjects': Subject.objects.filter(
            is_active=True,
            university__is_active=True
        ).select_related(
            'university'
        ).order_by('name'),
    }

    return render(
        request,
        'materials/material_list.html',
        context
    )


@login_required
def create_note(request):

    if request.method == 'POST':

        form = MarkdownNoteForm(request.POST)

        if form.is_valid():

            note = form.save(commit=False)
            note.material_type = 'NOTE'
            note.uploaded_by = request.user
            note.is_approved = False
            note.file = ''

            note.save()

            messages.success(
                request,
                'Markdown note created successfully and is awaiting approval.'
            )

            return redirect('material_list')

    else:
        form = MarkdownNoteForm()

    return render(
        request,
        'materials/note_create.html',
        {'form': form}
    )


def note_detail(request, pk):

    note = get_object_or_404(
        Material,
        pk=pk,
        material_type='NOTE',
        is_approved=True
    )

    rendered_content = markdown.markdown(
        note.content,
        extensions=['extra', 'fenced_code']
    )

    safe_content = bleach.clean(
        rendered_content,
        tags=[
            'h1', 'h2', 'h3', 'h4',
            'p', 'br', 'strong', 'em',
            'ul', 'ol', 'li',
            'blockquote', 'code', 'pre',
            'table', 'thead', 'tbody',
            'tr', 'th', 'td', 'hr',
            'a'
        ],
        attributes={
            'a': ['href', 'title'],
        },
        protocols=['http', 'https', 'mailto'],
        strip=True
    )

    return render(
        request,
        'materials/note_detail.html',
        {
            'note': note,
            'rendered_content': safe_content,
        }
    )


@login_required
def material_upload(request):

    if request.method == 'POST':

        form = MaterialUploadForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            material = form.save(commit=False)
            material.uploaded_by = request.user
            material.is_approved = False

            material.save()

            messages.success(
                request,
                'Material uploaded successfully and is awaiting approval.'
            )

            return redirect('material_list')

    else:
        form = MaterialUploadForm()

    return render(
        request,
        'materials/material_upload.html',
        {'form': form}
    )


@login_required
def material_download(request, pk):

    material = get_object_or_404(
        Material,
        pk=pk,
        is_approved=True
    )

    if not material.file:
        raise Http404('File not found.')

    try:

        response = FileResponse(
            material.file.open('rb'),
            as_attachment=True,
            filename=material.file.name.split('/')[-1]
        )

        material.downloads += 1

        material.save(
            update_fields=['downloads']
        )

        return response

    except (FileNotFoundError, OSError, ValueError):
        raise Http404('File not found.')
