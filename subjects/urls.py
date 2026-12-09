
from django.urls import path
from . import views

urlpatterns = [
    path('', views.subject_list, name='subject_list'),
    path('edit/<int:id>/', views.subject_edit, name='subject_edit'),
    path('delete/<int:id>/', views.subject_delete, name='subject_delete'),
]
