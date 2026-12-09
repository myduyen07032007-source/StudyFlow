from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q

from .models import Note
from .forms import NoteForm


@login_required
def note_list(request):
    notes = Note.objects.filter(user=request.user)

    keyword = request.GET.get('keyword', '').strip()

    if keyword:
        notes = notes.filter(
            Q(title__icontains=keyword) |
            Q(content__icontains=keyword)
        )

    notes = notes.order_by('-created_at')

    if request.method == 'POST':
        form = NoteForm(request.POST)

        if form.is_valid():
            note = form.save(commit=False)
            note.user = request.user
            note.save()

            messages.success(request, 'Đã thêm ghi chú thành công.')
            return redirect('note_list')
    else:
        form = NoteForm()

    return render(request, 'notes/note_list.html', {
        'notes': notes,
        'form': form,
        'keyword': keyword,
    })


@login_required
def note_edit(request, id):
    note = get_object_or_404(
        Note,
        id=id,
        user=request.user
    )

    if request.method == 'POST':
        form = NoteForm(request.POST, instance=note)

        if form.is_valid():
            form.save()
            messages.success(request, 'Đã cập nhật ghi chú thành công.')
            return redirect('note_list')
    else:
        form = NoteForm(instance=note)

    return render(request, 'notes/note_edit.html', {
        'form': form,
        'note': note
    })


@login_required
def note_delete(request, id):
    note = get_object_or_404(
        Note,
        id=id,
        user=request.user
    )

    if request.method == 'POST':
        note.delete()
        messages.success(request, 'Đã xóa ghi chú thành công.')
        return redirect('note_list')

    return render(request, 'notes/note_delete.html', {
        'note': note
    })