
from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib import messages

from materials.models import Material
from .models import Vote, Report


@login_required
@require_POST
def vote_material(request, material_id):

    material = get_object_or_404(Material, pk=material_id)

    vote_type = request.POST.get('vote_type')

    if vote_type not in ['1', '-1']:
        messages.error(request, 'Invalid vote.')
        return redirect('material_list')

    vote, created = Vote.objects.get_or_create(
        user=request.user,
        material=material,
        defaults={'vote_type': int(vote_type)}
    )

    if not created:
        vote.vote_type = int(vote_type)
        vote.save()

    messages.success(request, 'Your vote has been recorded.')

    return redirect('material_list')


@login_required
@require_POST
def report_material(request, material_id):

    material = get_object_or_404(Material, pk=material_id)

    reason = request.POST.get('reason', '').strip()
    description = request.POST.get('description', '').strip()

    if not reason:
        messages.error(request, 'Please select a report reason.')
        return redirect('material_list')

    Report.objects.create(
        user=request.user,
        material=material,
        reason=reason,
        description=description
    )

    messages.success(
        request,
        'Your report has been submitted successfully.'
    )

    return redirect('material_list')
