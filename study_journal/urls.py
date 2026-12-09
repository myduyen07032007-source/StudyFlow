
from django.urls import path
from . import views

urlpatterns = [
    path('', views.journal_list, name='journal_list'),
    path('edit/<int:id>/', views.journal_edit, name='journal_edit'),
    path('delete/<int:id>/', views.journal_delete, name='journal_delete'),
]
