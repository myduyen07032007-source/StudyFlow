from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from django.db import transaction
from django.db.models import Max

from .models import StudySession


@login_required
def complete_session(request, id):
    if request.method != 'POST':
        return redirect('schedule_list')

    rating_raw = request.POST.get('understanding_rating', '')
    try:
        rating = int(rating_raw)
    except (TypeError, ValueError):
        rating = 0

    if rating < 1 or rating > 5:
        messages.error(
            request,
            'Vui lòng chọn mức độ hiểu bài từ 1 đến 5.'
        )
        return redirect('schedule_list')

    notes = request.POST.get('notes', '').strip()

    with transaction.atomic():
        session = get_object_or_404(
            StudySession.objects.select_for_update().select_related(
                'task', 'subject'
            ),
            id=id,
            user=request.user
        )

        if session.schedule_status != 'confirmed':
            messages.error(
                request,
                'Bạn chỉ có thể hoàn thành buổi học đã được xác nhận.'
            )
            return redirect('schedule_list')

        if session.status == 'completed':
            messages.info(
                request,
                'Buổi học này đã được hoàn thành trước đó.'
            )
            return redirect('schedule_list')

        session.understanding_rating = rating
        session.notes = notes
        session.status = 'completed'
        session.save(update_fields=[
            'understanding_rating',
            'notes',
            'status'
        ])

        # Mức đánh giá 1 hoặc 2: thêm một buổi ôn tập cho chính công việc.
        if rating <= 2:
            last_number = StudySession.objects.filter(
                subject=session.subject
            ).aggregate(max_number=Max('session_number'))['max_number'] or 0

            StudySession.objects.create(
                user=request.user,
                subject=session.subject,
                task=session.task,
                session_number=last_number + 1,
                duration=session.duration,
                status='pending',
                schedule_status='unscheduled'
            )

        # Trạng thái công việc được suy ra từ toàn bộ buổi học.
        has_unfinished_sessions = session.task.sessions.exclude(
            status='completed'
        ).exists()

        session.task.status = (
            'in_progress' if has_unfinished_sessions else 'completed'
        )
        session.task.save(update_fields=['status'])

    if rating <= 2:
        messages.warning(
            request,
            'Đã hoàn thành buổi học và tạo thêm một buổi ôn tập. '
            'Hãy tạo lịch mới và xác nhận buổi ôn tập.'
        )
    else:
        messages.success(
            request,
            'Đã hoàn thành buổi học. Trạng thái công việc đã được cập nhật tự động.'
        )

    return redirect('schedule_list')
