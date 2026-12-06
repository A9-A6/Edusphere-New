
from django.shortcuts import render, redirect
from django.utils.http import url_has_allowed_host_and_scheme
from django.db.models import Q

from universities.models import University
from subjects.models import Subject
from materials.models import Material
from quizzes.models import Quiz
from community.models import Question as CommunityQuestion


def home(request):
    demo_user = {
        "first_name": "Alex",
        "last_name": "Barbara",
        "full_name": "Alex Barbara",
        "username": "alex_barbara",
        "email": "alex.barbara@edusphere.local",
        "account_type": "Demo Student",
        "mode": "Demo Mode",
    }

    return render(
        request,
        "core/home.html",
        {"demo_user": demo_user}
    )


def global_search(request):
    query = request.GET.get('q', '').strip()
    language = request.session.get('site_language', 'en')

    universities = University.objects.none()
    subjects = Subject.objects.none()
    materials = Material.objects.none()
    quizzes = Quiz.objects.none()
    community_questions = CommunityQuestion.objects.none()

    if query:
        universities = University.objects.filter(
            Q(name__icontains=query) |
            Q(short_name__icontains=query) |
            Q(city__icontains=query) |
            Q(country__icontains=query),
            is_active=True
        )

        subjects = Subject.objects.filter(
            Q(name__icontains=query) |
            Q(name_az__icontains=query) |
            Q(name_en__icontains=query) |
            Q(description__icontains=query) |
            Q(description_az__icontains=query) |
            Q(description_en__icontains=query) |
            Q(university__name__icontains=query),
            is_active=True,
            university__is_active=True
        ).select_related('university')

        materials = Material.objects.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(subject__name__icontains=query) |
            Q(subject__name_az__icontains=query) |
            Q(subject__name_en__icontains=query) |
            Q(subject__university__name__icontains=query),
            is_approved=True,
            subject__is_active=True
        ).select_related(
    'subject',
    'subject__university'
        )

        quizzes = Quiz.objects.filter(
            Q(title__icontains=query) |
            Q(title_en__icontains=query) |
            Q(description__icontains=query) |
            Q(description_en__icontains=query) |
            Q(subject__name__icontains=query) |
            Q(subject__name_az__icontains=query) |
            Q(subject__name_en__icontains=query),
            is_active=True,
            subject__is_active=True
        ).select_related(
    'subject',
    'subject__university'
        )

        community_questions = CommunityQuestion.objects.filter(
            Q(title__icontains=query) |
            Q(content__icontains=query) |
            Q(subject__name__icontains=query) |
            Q(subject__name_az__icontains=query) |
            Q(subject__name_en__icontains=query) |
            Q(university__name__icontains=query),
            status__in=['OPEN', 'SOLVED']
        ).select_related(
    'author',
    'subject',
    'university'
        )

    context = {
        'query': query,
        'universities': universities,
        'subjects': subjects,
        'materials': materials,
        'quizzes': quizzes,
        'community_questions': community_questions,
        'total_results': (
            universities.count() +
            subjects.count() +
            materials.count() +
            quizzes.count() +
            community_questions.count()
        ),
        'site_language': language,
    }

    return render(
        request,
        'core/search_results.html',
        context
    )


def set_language(request):
    if request.method == 'POST':
        language = request.POST.get('language')

        if language in ['az', 'en']:
            request.session['site_language'] = language

    next_url = request.POST.get('next', '/')

    if not url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()}
    ):
        next_url = '/'

    return redirect(next_url)
