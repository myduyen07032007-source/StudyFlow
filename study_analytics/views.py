
from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count
from django.shortcuts import render
from django.utils import timezone

from study_journal.models import StudyJournal


@login_required
def analytics_dashboard(request):
    journals = StudyJournal.objects.filter(user=request.user)

    # Tổng quan
    total_sessions = journals.count()

    total_minutes = journals.aggregate(
        total=Sum('duration')
    )['total'] or 0

    total_hours = total_minutes // 60
    remaining_minutes = total_minutes % 60

    average_minutes = (
        round(total_minutes / total_sessions)
        if total_sessions > 0 else 0
    )

    # Thống kê 7 ngày gần nhất, tính cả hôm nay
    today = timezone.localdate()
    weekly_data = []

    for offset in range(6, -1, -1):
        current_day = today - timedelta(days=offset)

        day_minutes = journals.filter(
            study_date=current_day
        ).aggregate(total=Sum('duration'))['total'] or 0

        weekly_data.append({
            'date': current_day,
            'label': current_day.strftime('%d/%m'),
            'minutes': day_minutes,
            'hours': round(day_minutes / 60, 1),
        })

    max_daily_minutes = max(
        [item['minutes'] for item in weekly_data] or [0]
    )

    for item in weekly_data:
        if max_daily_minutes > 0:
            item['bar_height'] = max(
                5,
                round(item['minutes'] / max_daily_minutes * 100)
            )
        else:
            item['bar_height'] = 0

    # Thống kê mức độ hiểu bài
    understanding_choices = [
        ('low', 'Chưa hiểu bài', 'low'),
        ('medium', 'Hiểu một phần', 'medium'),
        ('high', 'Đã hiểu bài', 'high'),
    ]

    understanding_stats = []

    for value, label, css_class in understanding_choices:
        count = journals.filter(
            understanding=value
        ).count()

        percentage = (
            round(count / total_sessions * 100)
            if total_sessions > 0 else 0
        )

        understanding_stats.append({
            'label': label,
            'count': count,
            'percentage': percentage,
            'css_class': css_class,
        })

    # Thống kê theo môn học
    subject_stats = []

    subjects = (
        journals
        .values('subject')
        .annotate(
            total_minutes=Sum('duration'),
            total_sessions=Count('id')
        )
        .order_by('-total_minutes')
    )

    for item in subjects:
        subject_id = item['subject']

        if subject_id is None:
            subject_name = 'Chưa chọn môn học'
        else:
            journal = journals.filter(
                subject_id=subject_id
            ).select_related('subject').first()

            subject_name = str(journal.subject)

        subject_stats.append({
            'name': subject_name,
            'minutes': item['total_minutes'] or 0,
            'hours': round((item['total_minutes'] or 0) / 60, 1),
            'sessions': item['total_sessions'],
        })

    max_subject_minutes = max(
        [item['minutes'] for item in subject_stats] or [0]
    )

    for item in subject_stats:
        if max_subject_minutes > 0:
            item['bar_width'] = round(
                item['minutes'] / max_subject_minutes * 100
            )
        else:
            item['bar_width'] = 0

    # Nhận xét dựa trên dữ liệu thực tế
    if total_sessions == 0:
        feedback = (
            'Bạn chưa có nhật ký học tập. '
            'Hãy ghi lại buổi học đầu tiên để bắt đầu theo dõi tiến độ nhé!'
        )
    else:
        high_count = journals.filter(
            understanding='high'
        ).count()

        low_count = journals.filter(
            understanding='low'
        ).count()

        if high_count > low_count:
            feedback = (
                'Bạn có nhiều buổi học đạt mức hiểu bài tốt hơn '
                'số buổi chưa hiểu. Hãy tiếp tục duy trì phương pháp học hiện tại!'
            )
        elif low_count > high_count:
            feedback = (
                'Số buổi chưa hiểu bài đang cao hơn số buổi đã hiểu. '
                'Bạn nên dành thêm thời gian ôn tập và ghi lại những phần còn khó.'
            )
        else:
            feedback = (
                'Hãy tiếp tục ghi nhật ký và tự đánh giá sau mỗi buổi học '
                'để nhận biết phương pháp nào hiệu quả nhất.'
            )

    return render(request, 'study_analytics/analytics_dashboard.html', {
        'total_sessions': total_sessions,
        'total_minutes': total_minutes,
        'total_hours': total_hours,
        'remaining_minutes': remaining_minutes,
        'average_minutes': average_minutes,
        'weekly_data': weekly_data,
        'understanding_stats': understanding_stats,
        'subject_stats': subject_stats,
        'feedback': feedback,
    })
