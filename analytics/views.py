
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Count, Sum
from django.db.models.functions import Coalesce

from universities.models import University
from subjects.models import Subject
from materials.models import Material
from quizzes.models import Quiz, QuizResult
from voting.models import Vote, Report


@login_required
def analytics_dashboard(request):

    # General Statistics
    total_users = User.objects.count()
    total_universities = University.objects.count()
    total_subjects = Subject.objects.count()
    total_materials = Material.objects.count()
    total_quizzes = Quiz.objects.count()
    total_quiz_results = QuizResult.objects.count()

    # Voting Statistics
    total_votes = Vote.objects.count()

    total_upvotes = Vote.objects.filter(
        vote_type=1
    ).count()

    total_downvotes = Vote.objects.filter(
        vote_type=-1
    ).count()

    # Report Statistics
    total_reports = Report.objects.count()

    pending_reports = Report.objects.filter(
        status='PENDING'
    ).count()

    reviewed_reports = Report.objects.filter(
        status='REVIEWED'
    ).count()

    resolved_reports = Report.objects.filter(
        status='RESOLVED'
    ).count()

    rejected_reports = Report.objects.filter(
        status='REJECTED'
    ).count()

    # Material Statistics
    approved_materials = Material.objects.filter(
        is_approved=True
    ).count()

    pending_materials = Material.objects.filter(
        is_approved=False
    ).count()

    total_downloads = Material.objects.aggregate(
        total=Coalesce(Sum('downloads'), 0)
    )['total']

    approval_rate = (
        round(approved_materials / total_materials * 100, 1)
        if total_materials > 0 else 0
    )

    # Popular Subjects
    popular_subjects = (
        Subject.objects
        .values('id', 'name')
        .annotate(material_count=Count('materials'))
        .order_by('-material_count')[:5]
    )

    # Recent Materials
    recent_materials = (
        Material.objects
        .select_related('subject', 'uploaded_by')
        .order_by('-created_at')[:5]
    )

    context = {
        # General Statistics
        'total_users': total_users,
        'total_universities': total_universities,
        'total_subjects': total_subjects,
        'total_materials': total_materials,
        'total_quizzes': total_quizzes,
        'total_quiz_results': total_quiz_results,

        # Voting Statistics
        'total_votes': total_votes,
        'total_upvotes': total_upvotes,
        'total_downvotes': total_downvotes,

        # Report Statistics
        'total_reports': total_reports,
        'pending_reports': pending_reports,
        'reviewed_reports': reviewed_reports,
        'resolved_reports': resolved_reports,
        'rejected_reports': rejected_reports,

        # Material Statistics
        'approved_materials': approved_materials,
        'pending_materials': pending_materials,
        'total_downloads': total_downloads,
        'approval_rate': approval_rate,

        # Other Statistics
        'popular_subjects': popular_subjects,
        'recent_materials': recent_materials,
    }

    return render(request, 'analytics/dashboard.html', context)
