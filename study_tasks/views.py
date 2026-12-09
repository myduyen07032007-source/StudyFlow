from datetime import datetime, timedelta

from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.db import models, transaction
from django.db.models import Max, Prefetch
from django.utils import timezone

from .models import StudyTask, StudySession, StudyAvailability
from .forms import StudyTaskForm, StudyAvailabilityForm
from subjects.models import Subject
from notes.models import Note
from study_journal.models import StudyJournal


def create_task_sessions(task):
    """
    Chia phần thời lượng còn thiếu của công việc thành các buổi học.
    Các buổi đã hoàn thành, đã đề xuất hoặc đã xác nhận được giữ nguyên.
    """
    if not task.estimated_duration:
        return 0

    session_duration = (
        task.subject.session_duration or task.estimated_duration
    )

    existing_duration = task.sessions.aggregate(
        total=models.Sum('duration')
    )['total'] or 0

    remaining_duration = task.estimated_duration - existing_duration
    if remaining_duration <= 0:
        return 0

    last_number = StudySession.objects.filter(
        subject=task.subject
    ).aggregate(max_number=Max('session_number'))['max_number'] or 0

    session_number = last_number + 1
    created_count = 0

    while remaining_duration > 0:
        current_duration = min(session_duration, remaining_duration)

        StudySession.objects.create(
            user=task.user,
            subject=task.subject,
            task=task,
            session_number=session_number,
            duration=current_duration,
            status='pending',
            schedule_status='unscheduled'
        )

        remaining_duration -= current_duration
        session_number += 1
        created_count += 1

    # Nếu công việc từng hoàn thành nhưng được bổ sung thời lượng,
    # đưa trạng thái trở lại Đang học.
    if created_count and task.sessions.filter(status='completed').exists():
        task.status = 'in_progress'
        task.save(update_fields=['status'])

    return created_count


@login_required
def task_list(request):
    if request.method == 'POST':
        form = StudyTaskForm(request.POST, user=request.user)

        if form.is_valid():
            with transaction.atomic():
                task = form.save(commit=False)
                task.user = request.user
                # Trạng thái do hệ thống quản lý, không lấy từ biểu mẫu.
                task.status = 'not_started'
                task.save()
                created_count = create_task_sessions(task)

            if created_count:
                messages.success(
                    request,
                    f'Đã thêm công việc và tự động tạo {created_count} buổi học.'
                )
            else:
                messages.warning(
                    request,
                    'Đã thêm công việc. Hãy nhập thời lượng dự kiến để tạo các buổi học.'
                )
            return redirect('task_list')

        messages.error(request, 'Vui lòng kiểm tra lại thông tin công việc.')
    else:
        form = StudyTaskForm(user=request.user)

    session_queryset = StudySession.objects.filter(
        user=request.user
    ).select_related('task').order_by('session_number', 'id')

    subjects = Subject.objects.filter(
        user=request.user
    ).prefetch_related(
        Prefetch(
            'study_sessions',
            queryset=session_queryset,
            to_attr='user_sessions'
        )
    ).order_by('name')

    tasks = StudyTask.objects.filter(
        user=request.user
    ).select_related('subject').order_by('-created_at')

    return render(request, 'study_tasks/task_list.html', {
        'form': form,
        'subjects': subjects,
        'tasks': tasks,
    })


@login_required
def task_edit(request, id):
    task = get_object_or_404(
        StudyTask,
        id=id,
        user=request.user
    )

    if request.method == 'POST':
        form = StudyTaskForm(
            request.POST,
            instance=task,
            user=request.user
        )

        if form.is_valid():
            with transaction.atomic():
                form.save()

                # Các buổi chưa xếp lịch có thể được tạo lại theo
                # thời lượng mới. Buổi đã học/đề xuất/xác nhận được giữ.
                task.sessions.filter(
                    status='pending',
                    schedule_status='unscheduled'
                ).delete()

                created_count = create_task_sessions(task)

                protected_duration = task.sessions.exclude(
                    status='pending',
                    schedule_status='unscheduled'
                ).aggregate(
                    total=models.Sum('duration')
                )['total'] or 0

            if (
                task.estimated_duration is not None
                and protected_duration > task.estimated_duration
            ):
                messages.warning(
                    request,
                    'Đã cập nhật công việc. Các buổi đã học hoặc đã xếp lịch '
                    'được giữ nguyên nên tổng thời lượng buổi hiện có lớn hơn '
                    'thời lượng dự kiến mới.'
                )
            else:
                messages.success(
                    request,
                    f'Đã cập nhật công việc. Đã tạo thêm {created_count} buổi học.'
                )
            return redirect('task_list')

        messages.error(request, 'Vui lòng kiểm tra lại thông tin công việc.')
    else:
        form = StudyTaskForm(instance=task, user=request.user)

    return render(request, 'study_tasks/task_edit.html', {
        'form': form,
        'task': task
    })


@login_required
def task_delete(request, id):
    task = get_object_or_404(
        StudyTask,
        id=id,
        user=request.user
    )

    if request.method == 'POST':
        task.delete()
        messages.success(
            request,
            'Đã xóa công việc và các buổi học liên quan.'
        )
        return redirect('task_list')

    return render(request, 'study_tasks/task_delete.html', {'task': task})


@login_required
def availability_list(request):
    if request.method == 'POST':
        form = StudyAvailabilityForm(request.POST)

        if form.is_valid():
            weekday = form.cleaned_data['weekday']
            start_time = form.cleaned_data['start_time']
            end_time = form.cleaned_data['end_time']

            overlapping = StudyAvailability.objects.filter(
                user=request.user,
                weekday=weekday,
                start_time__lt=end_time,
                end_time__gt=start_time
            ).exists()

            if overlapping:
                messages.error(
                    request,
                    'Khung giờ này bị trùng với một khung giờ đã thiết lập.'
                )
            else:
                availability = form.save(commit=False)
                availability.user = request.user
                availability.save()
                messages.success(request, 'Đã thêm khung giờ học rảnh.')
                return redirect('availability_list')
        else:
            messages.error(
                request,
                'Vui lòng kiểm tra lại thông tin khung giờ.'
            )
    else:
        form = StudyAvailabilityForm()

    availabilities = StudyAvailability.objects.filter(
        user=request.user
    ).order_by('weekday', 'start_time')

    return render(request, 'study_tasks/availability_list.html', {
        'form': form,
        'availabilities': availabilities,
    })


@login_required
def availability_delete(request, id):
    availability = get_object_or_404(
        StudyAvailability,
        id=id,
        user=request.user
    )

    if request.method == 'POST':
        availability.delete()
        messages.success(request, 'Đã xóa khung giờ rảnh.')

    return redirect('availability_list')


@login_required
def generate_schedule(request):
    """Tạo lịch đề xuất cho các buổi học đang chờ xếp lịch."""
    if request.method != 'POST':
        return redirect('schedule_list')

    availabilities = list(
        StudyAvailability.objects.filter(
            user=request.user
        ).order_by('weekday', 'start_time')
    )

    if not availabilities:
        messages.error(
            request,
            'Bạn cần thiết lập thời gian rảnh trước khi tạo lịch học.'
        )
        return redirect('availability_list')

    today = timezone.localdate()

    with transaction.atomic():
        # Lịch đề xuất cũ được đưa về chưa xếp lịch để tính lại.
        StudySession.objects.filter(
            user=request.user,
            schedule_status='proposed',
            status='pending'
        ).update(
            study_date=None,
            start_time=None,
            end_time=None,
            schedule_status='unscheduled'
        )

        confirmed_sessions = StudySession.objects.filter(
            user=request.user,
            schedule_status='confirmed',
            study_date__isnull=False
        )

        occupied = []
        for item in confirmed_sessions:
            if item.start_time and item.end_time:
                occupied.append((
                    datetime.combine(item.study_date, item.start_time),
                    datetime.combine(item.study_date, item.end_time)
                ))

        sessions = list(
            StudySession.objects.filter(
                user=request.user,
                status='pending',
                schedule_status='unscheduled'
            ).select_related('subject', 'task').order_by(
                'subject_id', 'session_number'
            )
        )

        proposed_count = 0
        unscheduled_count = 0

        for session in sessions:
            subject = session.subject
            start_date = subject.start_date or today
            end_date = subject.end_date or (today + timedelta(days=90))

            if start_date < today:
                start_date = today

            if session.task.due_date and session.task.due_date < end_date:
                end_date = session.task.due_date

            if end_date < start_date:
                unscheduled_count += 1
                continue

            assigned = False
            current_date = start_date

            while current_date <= end_date and not assigned:
                weekday = current_date.weekday()

                day_availabilities = [
                    item for item in availabilities
                    if item.weekday == weekday
                ]

                for availability in day_availabilities:
                    window_start = datetime.combine(
                        current_date, availability.start_time
                    )
                    window_end = datetime.combine(
                        current_date, availability.end_time
                    )
                    cursor = window_start

                    while (
                        cursor + timedelta(minutes=session.duration)
                        <= window_end
                    ):
                        proposed_end = cursor + timedelta(
                            minutes=session.duration
                        )

                        conflict_end = None
                        for occupied_start, occupied_end in occupied:
                            if (
                                cursor < occupied_end
                                and proposed_end > occupied_start
                            ):
                                conflict_end = occupied_end
                                break

                        if conflict_end:
                            cursor = conflict_end
                            continue

                        session.study_date = current_date
                        session.start_time = cursor.time()
                        session.end_time = proposed_end.time()
                        session.schedule_status = 'proposed'
                        session.save(update_fields=[
                            'study_date',
                            'start_time',
                            'end_time',
                            'schedule_status'
                        ])

                        occupied.append((cursor, proposed_end))
                        proposed_count += 1
                        assigned = True
                        break

                    if assigned:
                        break

                current_date += timedelta(days=1)

            if not assigned:
                unscheduled_count += 1

    if proposed_count:
        messages.success(
            request,
            f'Đã đề xuất lịch cho {proposed_count} buổi học. '
            'Hãy kiểm tra và xác nhận lịch.'
        )

    if unscheduled_count:
        messages.warning(
            request,
            f'Còn {unscheduled_count} buổi chưa xếp được lịch. '
            'Hãy mở rộng thời gian rảnh hoặc thời hạn môn học.'
        )

    if not proposed_count and not unscheduled_count:
        messages.info(request, 'Hiện không có buổi học nào cần xếp lịch.')

    return redirect('schedule_list')


@login_required
def schedule_list(request):
    proposed_sessions = StudySession.objects.filter(
        user=request.user,
        schedule_status='proposed',
        status='pending'
    ).select_related('subject', 'task').order_by(
        'study_date', 'start_time'
    )

    confirmed_sessions = StudySession.objects.filter(
        user=request.user,
        schedule_status='confirmed'
    ).select_related('subject', 'task').order_by(
        'study_date', 'start_time'
    )

    return render(request, 'study_tasks/schedule_list.html', {
        'proposed_sessions': proposed_sessions,
        'confirmed_sessions': confirmed_sessions,
    })


@login_required
def confirm_schedule(request):
    if request.method == 'POST':
        updated_count = StudySession.objects.filter(
            user=request.user,
            schedule_status='proposed',
            status='pending'
        ).update(schedule_status='confirmed')

        if updated_count:
            messages.success(
                request,
                f'Bạn đã xác nhận {updated_count} buổi học. '
                'Lịch học chính thức đã được cập nhật.'
            )
        else:
            messages.info(
                request,
                'Không có lịch đề xuất nào cần xác nhận.'
            )

    return redirect('schedule_list')


@login_required
def dashboard(request):
    subjects = Subject.objects.filter(user=request.user)
    tasks = StudyTask.objects.filter(user=request.user)
    notes = Note.objects.filter(user=request.user)
    journals = StudyJournal.objects.filter(user=request.user)
    sessions = StudySession.objects.filter(user=request.user)

    total_subjects = subjects.count()
    total_tasks = tasks.count()
    total_notes = notes.count()

    not_started = tasks.filter(status='not_started').count()
    in_progress = tasks.filter(status='in_progress').count()
    completed = tasks.filter(status='completed').count()

    total_journals = journals.count()
    total_study_minutes = sum(
        journals.values_list('duration', flat=True)
    )
    total_study_hours = total_study_minutes // 60
    remaining_study_minutes = total_study_minutes % 60

    total_sessions = sessions.count()
    completed_sessions = sessions.filter(status='completed').count()
    pending_sessions = sessions.filter(status='pending').count()
    in_progress_sessions = sessions.filter(status='in_progress').count()

    proposed_sessions = sessions.filter(
        schedule_status='proposed',
        status='pending'
    ).count()

    unscheduled_sessions = sessions.filter(
        schedule_status='unscheduled',
        status='pending'
    ).count()

    confirmed_sessions = sessions.filter(
        schedule_status='confirmed'
    ).count()

    progress = (
        completed / total_tasks * 100
        if total_tasks else 0
    )
    session_progress = (
        completed_sessions / total_sessions * 100
        if total_sessions else 0
    )

    return render(request, 'study_tasks/dashboard.html', {
        'total_subjects': total_subjects,
        'total_tasks': total_tasks,
        'total_notes': total_notes,
        'not_started': not_started,
        'in_progress': in_progress,
        'completed': completed,
        'progress': progress,
        'total_journals': total_journals,
        'total_study_minutes': total_study_minutes,
        'total_study_hours': total_study_hours,
        'remaining_study_minutes': remaining_study_minutes,
        'total_sessions': total_sessions,
        'completed_sessions': completed_sessions,
        'pending_sessions': pending_sessions,
        'in_progress_sessions': in_progress_sessions,
        'proposed_sessions': proposed_sessions,
        'unscheduled_sessions': unscheduled_sessions,
        'confirmed_sessions': confirmed_sessions,
        'session_progress': session_progress,
    })
