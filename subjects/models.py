
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator


class Subject(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    name = models.CharField(max_length=200)

    description = models.TextField(
        blank=True,
        null=True
    )

    start_date = models.DateField(
        null=True,
        blank=True,
        verbose_name="Ngày bắt đầu học"
    )

    end_date = models.DateField(
        null=True,
        blank=True,
        verbose_name="Ngày kết thúc dự kiến"
    )

    target_sessions = models.PositiveIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1)],
        verbose_name="Số buổi học mục tiêu"
    )

    session_duration = models.PositiveIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1)],
        verbose_name="Thời lượng mỗi buổi (phút)"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
