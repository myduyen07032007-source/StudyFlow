
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction, connection

from .models import Subject
from .forms import SubjectForm

from study_tasks.models import StudyTask, StudySession
from study_journal.models import StudyJournal


@login_required
def subject_list(request):
    subjects = Subject.objects.filter(
        user=request.user
    ).order_by('-created_at')

    if request.method == 'POST':
        form = SubjectForm(request.POST)

        if form.is_valid():
            subject = form.save(commit=False)
            subject.user = request.user
            subject.save()

            messages.success(request, 'Đã thêm môn học thành công.')
            return redirect('subject_list')

        messages.error(request, 'Vui lòng kiểm tra lại thông tin môn học.')
    else:
        form = SubjectForm()

    return render(request, 'subjects/subject_list.html', {
        'subjects': subjects,
        'form': form
    })


@login_required
def subject_edit(request, id):
    subject = get_object_or_404(
        Subject,
        id=id,
        user=request.user
    )

    if request.method == 'POST':
        form = SubjectForm(request.POST, instance=subject)

        if form.is_valid():
            form.save()
            messages.success(request, 'Đã cập nhật môn học thành công.')
            return redirect('subject_list')

        messages.error(request, 'Vui lòng kiểm tra lại thông tin môn học.')
    else:
        form = SubjectForm(instance=subject)

    return render(request, 'subjects/subject_edit.html', {
        'form': form,
        'subject': subject
    })


@login_required
def subject_delete(request, id):
    subject = get_object_or_404(
        Subject,
        id=id,
        user=request.user
    )

    if request.method == 'POST':
        try:
            with transaction.atomic():

                # 1. Ngắt liên kết Quiz cũ với môn học.
                # Giữ nguyên dữ liệu Quiz, không xóa Quiz.
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        UPDATE quiz_center_quiz
                        SET subject_id = NULL
                        WHERE subject_id = %s
                        """,
                        [subject.id]
                    )

                # 2. Giữ nhật ký học tập, chỉ bỏ liên kết môn học.
                StudyJournal.objects.filter(
                    subject=subject,
                    user=request.user
                ).update(subject=None)

                # 3. Xóa các buổi học liên quan.
                StudySession.objects.filter(
                    subject=subject,
                    user=request.user
                ).delete()

                # 4. Xóa các công việc học tập liên quan.
                StudyTask.objects.filter(
                    subject=subject,
                    user=request.user
                ).delete()

                # 5. Cuối cùng xóa môn học.
                subject.delete()

            messages.success(
                request,
                'Đã xóa môn học thành công. '
                'Nhật ký học tập và dữ liệu Quiz cũ vẫn được giữ lại.'
            )

        except Exception as e:
            messages.error(
                request,
                f'Không thể xóa môn học. Chi tiết lỗi: {str(e)}'
            )

        return redirect('subject_list')

    return render(request, 'subjects/subject_delete.html', {
        'subject': subject
    })
