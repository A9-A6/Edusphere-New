
from django.urls import path
from . import views

urlpatterns = [
    path(
        'material/<int:material_id>/vote/',
        views.vote_material,
        name='vote_material'
    ),
    path(
        'material/<int:material_id>/report/',
        views.report_material,
        name='report_material'
    ),
]
