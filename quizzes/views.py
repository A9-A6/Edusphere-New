
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.contrib import messages

from .models import Quiz, Answer, QuizResult


def quiz_list(request):
    quizzes = (
        Quiz.objects
        .filter(is_active=True)
        .select_related('subject')
        .prefetch_related('questions')
        .order_by('-created_at')
    )

    return render(request, 'quizzes/quiz_list.html', {
        'quizzes': quizzes,
    })


def quiz_detail(request, quiz_id):
    quiz = get_object_or_404(
        Quiz.objects
        .filter(is_active=True)
        .select_related('subject')
        .prefetch_related('questions'),
        id=quiz_id
    )

    return render(request, 'quizzes/quiz_detail.html', {
        'quiz': quiz,
        'question_count': len(quiz.questions.all()),
    })


@login_required(login_url='login')
def quiz_start(request, quiz_id):
    quiz = get_object_or_404(
        Quiz.objects.filter(is_active=True),
        id=quiz_id
    )

    questions = (
        quiz.questions
        .prefetch_related('answers')
        .order_by('order')
    )

    session_key = f'quiz_start_{quiz.id}'

    # Səhifə yenilənəndə vaxtı sıfırlamırıq
    if session_key not in request.session:
        request.session[session_key] = timezone.now().timestamp()

    return render(request, 'quizzes/quiz_take.html', {
        'quiz': quiz,
        'questions': questions,
    })


@login_required(login_url='login')
def quiz_submit(request, quiz_id):

    if request.method != 'POST':
        return redirect('quiz_detail', quiz_id=quiz_id)

    quiz = get_object_or_404(
        Quiz.objects.filter(is_active=True),
        id=quiz_id
    )

    session_key = f'quiz_start_{quiz.id}'
    start_time = request.session.get(session_key)

    if start_time is None:
        messages.error(request, 'Quiz session not found. Please start again.')
        return redirect('quiz_detail', quiz_id=quiz.id)

    # Server tərəfində vaxt limitini yoxlayırıq
    elapsed_seconds = timezone.now().timestamp() - start_time
    time_limit_seconds = quiz.time_limit * 60

    if elapsed_seconds > time_limit_seconds:
        request.session.pop(session_key, None)
        messages.error(request, 'Time limit exceeded. Please try again.')
        return redirect('quiz_detail', quiz_id=quiz.id)

    questions = list(
        quiz.questions.all().order_by('order')
    )

    total_questions = len(questions)
    total_points = sum(question.points for question in questions)

    # Düzgün cavabların ID-lərini və sual ID-lərini alırıq
    correct_answers = dict(
        Answer.objects.filter(
            question__quiz=quiz,
            is_correct=True
        ).values_list('question_id', 'id')
    )

    correct_count = 0
    earned_points = 0

    for question in questions:
        selected_answer = request.POST.get(
            f'question_{question.id}'
        )

        if not selected_answer:
            continue

        try:
            selected_answer_id = int(selected_answer)
        except (ValueError, TypeError):
            continue

        if correct_answers.get(question.id) == selected_answer_id:
            correct_count += 1
            earned_points += question.points

    score = (
        (earned_points / total_points) * 100
        if total_points > 0 else 0
    )

    result = QuizResult.objects.create(
        user=request.user,
        quiz=quiz,
        score=round(score, 2),
        total_questions=total_questions,
        correct_answers=correct_count
    )

    request.session.pop(session_key, None)

    return render(request, 'quizzes/quiz_result.html', {
        'quiz': quiz,
        'result': result,
        'passed': score >= quiz.passing_score,
        'earned_points': earned_points,
        'total_points': total_points,
    })
