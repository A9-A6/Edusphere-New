
from django.urls import path
from . import views

app_name = 'community'

urlpatterns = [
    path('', views.community_home, name='home'),
    path('question/<int:pk>/', views.question_detail, name='question_detail'),
    path('ask/', views.ask_question, name='ask_question'),
    path('question/<int:pk>/answer/', views.add_answer, name='add_answer'),
    path('answer/<int:pk>/vote/', views.vote_answer, name='vote_answer'),
    path('question/<int:pk>/solve/', views.mark_solved, name='mark_solved'),
    path('report/', views.create_report, name='create_report'),
]
