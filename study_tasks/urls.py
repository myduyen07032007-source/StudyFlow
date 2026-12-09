
from django.urls import path
from . import views
from . import session_progress

urlpatterns = [
    path('', views.task_list, name='task_list'),
    path('dashboard/', views.dashboard, name='dashboard'),

    path('edit/<int:id>/', views.task_edit, name='task_edit'),
    path('delete/<int:id>/', views.task_delete, name='task_delete'),

    path(
        'availability/',
        views.availability_list,
        name='availability_list'
    ),

    path(
        'availability/delete/<int:id>/',
        views.availability_delete,
        name='availability_delete'
    ),

    path(
        'schedule/',
        views.schedule_list,
        name='schedule_list'
    ),

    path(
        'schedule/generate/',
        views.generate_schedule,
        name='generate_schedule'
    ),

    path(
        'schedule/confirm/',
        views.confirm_schedule,
        name='confirm_schedule'
    ),

    path(
        'session/complete/<int:id>/',
        session_progress.complete_session,
        name='complete_session'
    ),
]
