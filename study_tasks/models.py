
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
from subjects.models import Subject


class StudyTask(models.Model):

    STATUS_CHOICES = [
        ('not_started', 'Chưa bắt đầu'),
        ('in_progress', 'Đang học'),
        ('completed', 'Hoàn thành'),
    ]

    PRIORITY_CHOICES = [
        ('low', 'Thấp'),
        ('medium', 'Trung bình'),
        ('high', 'Cao'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE
    )

    title = models.CharField(max_length=200)

    description = models.TextField(
        blank=True,
        null=True
    )

    estimated_duration = models.PositiveIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1)],
        verbose_name="Thời lượng dự kiến (phút)"
    )

    priority = models.CharField(
        max_length=10,
        choices=PRIORITY_CHOICES,
        default='medium',
        verbose_name="Mức độ ưu tiên"
    )

    due_date = models.DateField(
        blank=True,
        null=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='not_started'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class StudySession(models.Model):

    STATUS_CHOICES = [
        ('pending', 'Chưa học'),
        ('in_progress', 'Đang học'),
        ('completed', 'Hoàn thành'),
    ]

    SCHEDULE_CHOICES = [
        ('unscheduled', 'Chưa xếp lịch'),
        ('proposed', 'Chờ xác nhận'),
        ('confirmed', 'Đã xác nhận'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='study_sessions'
    )

    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name='study_sessions'
    )

    task = models.ForeignKey(
        StudyTask,
        on_delete=models.CASCADE,
        related_name='sessions'
    )

    session_number = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        verbose_name="Số thứ tự buổi học"
    )

    duration = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        verbose_name="Thời lượng buổi học (phút)"
    )

    study_date = models.DateField(
        null=True,
        blank=True,
        verbose_name="Ngày học"
    )

    start_time = models.TimeField(
        null=True,
        blank=True,
        verbose_name="Giờ bắt đầu"
    )

    end_time = models.TimeField(
        null=True,
        blank=True,
        verbose_name="Giờ kết thúc"
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name="Trạng thái buổi học"
    )

    schedule_status = models.CharField(
        max_length=20,
        choices=SCHEDULE_CHOICES,
        default='unscheduled',
        verbose_name="Trạng thái xếp lịch"
    )

    understanding_rating = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5)
        ],
        verbose_name="Mức độ hiểu bài (1-5)"
    )

    notes = models.TextField(
        blank=True,
        null=True,
        verbose_name="Ghi chú sau buổi học"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['subject_id', 'session_number']
        constraints = [
            models.UniqueConstraint(
                fields=['subject', 'session_number'],
                name='unique_subject_session_number'
            )
        ]

    def __str__(self):
        return f"Buổi {self.session_number} - {self.task.title}"


class StudyAvailability(models.Model):

    WEEKDAY_CHOICES = [
        (0, 'Thứ Hai'),
        (1, 'Thứ Ba'),
        (2, 'Thứ Tư'),
        (3, 'Thứ Năm'),
        (4, 'Thứ Sáu'),
        (5, 'Thứ Bảy'),
        (6, 'Chủ Nhật'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='study_availabilities'
    )

    weekday = models.PositiveSmallIntegerField(
        choices=WEEKDAY_CHOICES,
        verbose_name="Ngày trong tuần"
    )

    start_time = models.TimeField(
        verbose_name="Giờ bắt đầu rảnh"
    )

    end_time = models.TimeField(
        verbose_name="Giờ kết thúc rảnh"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['weekday', 'start_time']
        verbose_name = "Thời gian rảnh"
        verbose_name_plural = "Thời gian rảnh"

    def clean(self):
        if self.start_time and self.end_time:
            if self.end_time <= self.start_time:
                raise ValidationError(
                    'Giờ kết thúc phải sau giờ bắt đầu.'
                )

    def __str__(self):
        return (
            f"{self.user.username} - "
            f"{self.get_weekday_display()} "
            f"{self.start_time.strftime('%H:%M')} - "
            f"{self.end_time.strftime('%H:%M')}"
        )
