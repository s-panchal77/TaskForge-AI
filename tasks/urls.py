from django.urls import path
from . import views

urlpatterns = [
    # Authentication
    path('register/', views.register_view, name='register'),
    
    # NLP Parsing (FEATURE 1)
    path('parse-nlp/', views.parse_nlp_view, name='parse_nlp'),
    
    # Task CRUD
    path('', views.task_list_view, name='task_list'),
    path('create/', views.task_create_view, name='task_create'),
    path('update/<int:pk>/', views.task_update_view, name='task_update'),
    path('delete/<int:pk>/', views.task_delete_view, name='task_delete'),
    
    # Priority Suggestions (FEATURE 2)
    path('apply-suggestion/<int:pk>/', views.apply_suggestion_view, name='apply_suggestion'),
    
    # Task Breakdown (FEATURE 3)
    path('breakdown/<int:pk>/', views.task_breakdown_view, name='task_breakdown'),
    path('breakdown/<int:pk>/create/', views.create_subtasks_view, name='create_subtasks'),
]