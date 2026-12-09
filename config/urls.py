from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),

    path('accounts/', include('allauth.urls')),

    path('subjects/', include('subjects.urls')),
    path('study-tasks/', include('study_tasks.urls')),
    path('notes/', include('notes.urls')),
    path('study-journal/', include('study_journal.urls')),
    path('analytics/', include('study_analytics.urls')),

]