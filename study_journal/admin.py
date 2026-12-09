
from django.contrib import admin
from .models import StudyJournal


@admin.register(StudyJournal)
class StudyJournalAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'user',
        'subject',
        'study_date',
        'duration',
        'understanding',
    )

    list_filter = (
        'study_date',
        'understanding',
        'subject',
    )

    search_fields = (
        'user__username',
        'content',
        'difficulty',
    )

    ordering = ('-study_date',)
