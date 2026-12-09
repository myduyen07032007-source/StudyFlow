
from django import forms
from .models import Subject


class SubjectForm(forms.ModelForm):

    class Meta:
        model = Subject

        fields = [
            'name',
            'description',
            'start_date',
            'end_date',
            'target_sessions',
            'session_duration',
        ]

        labels = {
            'name': 'Tên môn học',
            'description': 'Mô tả môn học',
            'start_date': 'Ngày bắt đầu học',
            'end_date': 'Ngày kết thúc dự kiến',
            'target_sessions': 'Số buổi học mục tiêu',
            'session_duration': 'Thời lượng mỗi buổi (phút)',
        }

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nhập tên môn học'
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Nhập mô tả môn học',
                'rows': 4
            }),

            'start_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),

            'end_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),

            'target_sessions': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ví dụ: 12',
                'min': 1
            }),

            'session_duration': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ví dụ: 90',
                'min': 1
            }),
        }

    def clean(self):
        cleaned_data = super().clean()

        start_date = cleaned_data.get('start_date')
        end_date = cleaned_data.get('end_date')

        if start_date and end_date and end_date < start_date:
            self.add_error(
                'end_date',
                'Ngày kết thúc phải sau hoặc bằng ngày bắt đầu.'
            )

        return cleaned_data
