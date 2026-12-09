from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q

from subjects.models import Subject
from .models import StudyJournal
from .forms import StudyJournalForm


@login_required
def journal_list(request):
    journals = StudyJournal.objects.filter(user=request.user)

    keyword = request.GET.get('keyword', '').strip()
    subject_id = request.GET.get('subject', '')

    if keyword:
        journals = journals.filter(
            Q(content__icontains=keyword) |
            Q(difficulty__icontains=keyword)
        )

    if subject_id:
        journals = journals.filter(subject_id=subject_id)

    journals = journals.select_related('subject').order_by(
        '-study_date', '-created_at'
    )

    if request.method == 'POST':
        form = StudyJournalForm(request.POST)
        form.fields['subject'].queryset = Subject.objects.filter(
            user=request.user
        )

        if form.is_valid():
            journal = form.save(commit=False)
            journal.user = request.user
            journal.save()

            messages.success(
                request,
                'Đã lưu nhật ký học tập thành công.'
            )
            return redirect('journal_list')
    else:
        form = StudyJournalForm()
        form.fields['subject'].queryset = Subject.objects.filter(
            user=request.user
        )

    return render(request, 'study_journal/journal_list.html', {
        'journals': journals,
        'form': form,
        'keyword': keyword,
        'selected_subject': subject_id,
        'subjects': Subject.objects.filter(user=request.user),
    })


@login_required
def journal_edit(request, id):
    journal = get_object_or_404(
        StudyJournal,
        id=id,
        user=request.user
    )

    if request.method == 'POST':
        form = StudyJournalForm(request.POST, instance=journal)
        form.fields['subject'].queryset = Subject.objects.filter(
            user=request.user
        )

        if form.is_valid():
            form.save()
            messages.success(
                request,
                'Đã cập nhật nhật ký học tập thành công.'
            )
            return redirect('journal_list')
    else:
        form = StudyJournalForm(instance=journal)
        form.fields['subject'].queryset = Subject.objects.filter(
            user=request.user
        )

    return render(request, 'study_journal/journal_edit.html', {
        'form': form,
        'journal': journal,
    })


@login_required
def journal_delete(request, id):
    journal = get_object_or_404(
        StudyJournal,
        id=id,
        user=request.user
    )

    if request.method == 'POST':
        journal.delete()
        messages.success(
            request,
            'Đã xóa nhật ký học tập thành công.'
        )
        return redirect('journal_list')

    return render(request, 'study_journal/journal_delete.html', {
        'journal': journal,
    })