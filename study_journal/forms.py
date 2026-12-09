
from django import forms
from .models import StudyJournal


class StudyJournalForm(forms.ModelForm):

    class Meta:
        model = StudyJournal

        fields = [
            'study_date',
            'subject',
            'duration',
            'content',
            'understanding',
            'difficulty',
        ]

        labels = {
            'study_date': 'Ngày học',
            'subject': 'Môn học',
            'duration': 'Thời lượng học (phút)',
            'content': 'Nội dung đã học',
            'understanding': 'Mức độ hiểu bài',
            'difficulty': 'Khó khăn gặp phải',
        }

        widgets = {
            'study_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),

            'subject': forms.Select(attrs={
                'class': 'form-control',
            }),

            'duration': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ví dụ: 90',
                'min': 1,
            }),

            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Hôm nay bạn đã học những nội dung gì?',
            }),

            'understanding': forms.Select(attrs={
                'class': 'form-control',
            }),

            'difficulty': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Bạn gặp khó khăn gì khi học? (Không bắt buộc)',
            }),
        }

    def clean_duration(self):
        duration = self.cleaned_data.get('duration')

        if duration is None or duration <= 0:
            raise forms.ValidationError(
                'Thời lượng học phải lớn hơn 0 phút.'
            )

        return duration

    def clean_content(self):
        content = self.cleaned_data.get('content', '').strip()

        if not content:
            raise forms.ValidationError(
                'Vui lòng nhập nội dung đã học.'
            )

        return content
