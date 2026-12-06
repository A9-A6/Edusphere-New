
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.db import transaction
from django.db.models import Q, Exists, OuterRef

from .models import Question, Answer, HelpfulVote, Report
from subjects.models import Subject


# --------------------------------------------------
# LANGUAGE HELPER
# --------------------------------------------------

def get_site_language(request):
    language = request.session.get('site_language', 'en')

    if language not in ['az', 'en']:
        language = 'en'

    return language


def prepare_subjects(subjects, language):
    for subject in subjects:
        subject.display_name = subject.get_name(language)

    return subjects


# --------------------------------------------------
# COMMUNITY HOME
# --------------------------------------------------

def community_home(request):
    site_language = get_site_language(request)

    questions = Question.objects.select_related(
        'author',
        'university',
        'subject'
    ).prefetch_related('answers')

    search = request.GET.get('q', '').strip()
    status = request.GET.get('status', '').strip()
    subject_id = request.GET.get('subject', '').strip()

    if search:
        questions = questions.filter(
            Q(title__icontains=search) |
            Q(content__icontains=search)
        )

    # Cavabı olan sualları yoxlamaq üçün alt sorğu
    answer_exists = Answer.objects.filter(
        question_id=OuterRef('pk')
    )

    if status == 'OPEN':
        questions = questions.filter(
            status='OPEN'
        ).filter(
            ~Exists(answer_exists)
        )

    elif status == 'ANSWERED':
        questions = questions.filter(
            status='OPEN'
        ).filter(
            Exists(answer_exists)
        )

    elif status == 'SOLVED':
        questions = questions.filter(status='SOLVED')

    if subject_id.isdigit():
        questions = questions.filter(
            subject_id=int(subject_id)
        )

    subjects = Subject.objects.filter(
        is_active=True
    ).select_related('university')

    subjects = prepare_subjects(subjects, site_language)

    for question in questions:
        if question.subject:
            question.subject.display_name = (
                question.subject.get_name(site_language)
            )

    return render(request, 'community/home.html', {
        'questions': questions,
        'subjects': subjects,
        'site_language': site_language,
    })


# --------------------------------------------------
# QUESTION DETAIL
# --------------------------------------------------

def question_detail(request, pk):

    site_language = get_site_language(request)

    question = get_object_or_404(
        Question.objects.select_related(
            'author',
            'university',
            'subject'
        ).prefetch_related(
            'answers__author',
            'answers__helpful_votes'
        ),
        pk=pk
    )

    answers = question.answers.all()

    if question.subject:
        question.subject.display_name = (
            question.subject.get_name(site_language)
        )

    return render(request, 'community/question_detail.html', {
        'question': question,
        'answers': answers,
        'site_language': site_language,
    })


# --------------------------------------------------
# ASK QUESTION
# --------------------------------------------------

@login_required
def ask_question(request):

    site_language = get_site_language(request)

    if request.method == 'POST':

        title = request.POST.get('title', '').strip()
        content = request.POST.get('content', '').strip()
        subject_id = request.POST.get('subject', '').strip()

        if not title or not content:

            messages.error(
                request,
                'Title and question details are required.'
                if site_language == 'en'
                else 'Sualın başlığı və mətni mütləq doldurulmalıdır.'
            )

        elif len(title) > 250:

            messages.error(
                request,
                'The title cannot exceed 250 characters.'
                if site_language == 'en'
                else 'Başlıq 250 simvoldan uzun ola bilməz.'
            )

        elif len(content) > 10000:

            messages.error(
                request,
                'The question cannot exceed 10,000 characters.'
                if site_language == 'en'
                else 'Sualın mətni 10.000 simvoldan uzun ola bilməz.'
            )

        else:

            subject = None

            if subject_id:

                if not subject_id.isdigit():

                    messages.error(
                        request,
                        'Invalid subject selection.'
                        if site_language == 'en'
                        else 'Yanlış fənn seçimi.'
                    )

                    return redirect('community:ask_question')

                subject = get_object_or_404(
                    Subject,
                    pk=int(subject_id),
                    is_active=True
                )

            university = None

            if subject:
                university = subject.university

            else:
                try:
                    university = request.user.profile.university
                except Exception:
                    university = None

            Question.objects.create(
                author=request.user,
                title=title,
                content=content,
                subject=subject,
                university=university,
            )

            messages.success(
                request,
                'Your question has been published successfully.'
                if site_language == 'en'
                else 'Sualınız uğurla paylaşıldı.'
            )

            return redirect('community:home')

    subjects = Subject.objects.filter(
        is_active=True
    ).select_related('university')

    subjects = prepare_subjects(subjects, site_language)

    return render(request, 'community/ask_question.html', {
        'subjects': subjects,
        'site_language': site_language,
    })


# --------------------------------------------------
# ADD ANSWER
# --------------------------------------------------

@login_required
@require_POST
def add_answer(request, pk):

    question = get_object_or_404(Question, pk=pk)

    if question.status != 'OPEN':

        messages.error(
            request,
            'This question is no longer accepting answers.'
        )

        return redirect(
            'community:question_detail',
            pk=pk
        )

    content = request.POST.get('content', '').strip()

    if not content:

        messages.error(
            request,
            'Answer cannot be empty.'
        )

    elif len(content) > 10000:

        messages.error(
            request,
            'Answer is too long.'
        )

    else:

        Answer.objects.create(
            question=question,
            author=request.user,
            content=content,
        )

        messages.success(
            request,
            'Your answer has been added successfully.'
        )

    return redirect(
        'community:question_detail',
        pk=pk
    )


# --------------------------------------------------
# VOTE ANSWER
# --------------------------------------------------

@login_required
@require_POST
def vote_answer(request, pk):

    answer = get_object_or_404(Answer, pk=pk)

    if answer.author_id == request.user.id:

        messages.error(
            request,
            'You cannot vote for your own answer.'
        )

        return redirect(
            'community:question_detail',
            pk=answer.question_id
        )

    vote, created = HelpfulVote.objects.get_or_create(
        answer=answer,
        user=request.user
    )

    if not created:

        vote.delete()

        messages.info(
            request,
            'Your vote has been removed.'
        )

    else:

        messages.success(
            request,
            'Your vote has been recorded.'
        )

    return redirect(
        'community:question_detail',
        pk=answer.question_id
    )


# --------------------------------------------------
# MARK QUESTION AS SOLVED
# --------------------------------------------------

@login_required
@require_POST
def mark_solved(request, pk):

    question = get_object_or_404(Question, pk=pk)

    if question.author_id != request.user.id:

        messages.error(
            request,
            'Only the question author can accept an answer.'
        )

        return redirect(
            'community:question_detail',
            pk=pk
        )

    if question.status != 'OPEN':

        messages.error(
            request,
            'This question is already solved or closed.'
        )

        return redirect(
            'community:question_detail',
            pk=pk
        )

    answer_id = request.POST.get('answer_id', '').strip()

    if not answer_id.isdigit():

        messages.error(
            request,
            'Please select a valid answer.'
        )

        return redirect(
            'community:question_detail',
            pk=pk
        )

    with transaction.atomic():

        answer = get_object_or_404(
            Answer,
            pk=int(answer_id),
            question=question
        )

        Answer.objects.filter(
            question=question
        ).update(is_accepted=False)

        answer.is_accepted = True

        answer.save(
            update_fields=['is_accepted']
        )

        question.status = 'SOLVED'

        question.save(
            update_fields=['status', 'updated_at']
        )

    messages.success(
        request,
        'The question has been marked as solved.'
    )

    return redirect(
        'community:question_detail',
        pk=pk
    )


# --------------------------------------------------
# CREATE REPORT
# --------------------------------------------------

@login_required
@require_POST
def create_report(request):

    question_id = request.POST.get('question_id', '').strip()
    answer_id = request.POST.get('answer_id', '').strip()
    reason = request.POST.get('reason', '').strip()
    details = request.POST.get('details', '').strip()

    if bool(question_id) == bool(answer_id):

        messages.error(
            request,
            'Please select exactly one post to report.'
        )

        return redirect('community:home')

    if not reason:

        messages.error(
            request,
            'Please provide a report reason.'
        )

        return redirect('community:home')

    if question_id:

        if not question_id.isdigit():

            messages.error(
                request,
                'Invalid question selection.'
            )

            return redirect('community:home')

        question = get_object_or_404(
            Question,
            pk=int(question_id)
        )

        answer = None

        target_url = redirect(
            'community:question_detail',
            pk=question.pk
        ).url

        author_id = question.author_id

    else:

        if not answer_id.isdigit():

            messages.error(
                request,
                'Invalid answer selection.'
            )

            return redirect('community:home')

        answer = get_object_or_404(
            Answer,
            pk=int(answer_id)
        )

        question = None

        target_url = redirect(
            'community:question_detail',
            pk=answer.question_id
        ).url

        author_id = answer.author_id

    if author_id == request.user.id:

        messages.error(
            request,
            'You cannot report your own post.'
        )

        return redirect(target_url)

    Report.objects.create(
        question=question,
        answer=answer,
        reporter=request.user,
        reason=reason[:200],
        details=details,
    )

    messages.success(
        request,
        'Your report has been submitted for moderator review.'
    )

    return redirect(target_url)
