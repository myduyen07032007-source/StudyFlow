
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

from subjects.models import Subject


class StudyJournal(models.Model):

    UNDERSTANDING_CHOICES = [
        ('low', 'Chưa hiểu bài'),
        ('medium', 'Hiểu một phần'),
        ('high', 'Đã hiểu bài'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='study_journals'
    )

    subject = models.ForeignKey(
        Subject,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='study_journals'
    )

    study_date = models.DateField(
        default=timezone.localdate,
        verbose_name='Ngày học'
    )

    duration = models.PositiveIntegerField(
        verbose_name='Thời lượng học (phút)'
    )

    content = models.TextField(
        verbose_name='Nội dung đã học'
    )

    understanding = models.CharField(
        max_length=20,
        choices=UNDERSTANDING_CHOICES,
        default='medium',
        verbose_name='Mức độ hiểu bài'
    )

    difficulty = models.TextField(
        blank=True,
        verbose_name='Khó khăn gặp phải'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-study_date', '-created_at']
        verbose_name = 'Nhật ký học tập'
        verbose_name_plural = 'Nhật ký học tập'

    def __str__(self):
        return f'{self.user.username} - {self.study_date}'
