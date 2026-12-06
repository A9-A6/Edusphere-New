
from django.urls import path
from . import views

urlpatterns = [
    path('', views.material_list, name='material_list'),
    path('upload/', views.material_upload, name='material_upload'),
    path('<int:pk>/download/', views.material_download, name='material_download'),
    path('notes/create/', views.create_note, name='create_note'),
    path('notes/<int:pk>/', views.note_detail, name='note_detail'),
]

