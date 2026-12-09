from django import forms
from .models import StudyTask, StudyAvailability


class StudyTaskForm(forms.ModelForm):
    class Meta:
        model = StudyTask
        fields = [
            'subject',
            'title',
            'description',
            'estimated_duration',
            'priority',
            'due_date',
        ]
        labels = {
            'subject': 'Môn học',
            'title': 'Tên công việc',
            'description': 'Mô tả công việc',
            'estimated_duration': 'Thời lượng dự kiến (phút)',
            'priority': 'Mức độ ưu tiên',
            'due_date': 'Hạn hoàn thành',
        }
        widgets = {
            'subject': forms.Select(attrs={'class': 'form-control'}),
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nhập tên công việc'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Nhập mô tả công việc',
                'rows': 4
            }),
            'estimated_duration': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ví dụ: 180',
                'min': 1
            }),
            'priority': forms.Select(attrs={'class': 'form-control'}),
            'due_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

        if user is not None:
            self.fields['subject'].queryset = (
                self.fields['subject'].queryset.filter(user=user)
            )

        # Không đổi môn học sau khi công việc đã có buổi học,
        # tránh các buổi cũ và mới thuộc hai môn khác nhau.
        if self.instance.pk and self.instance.sessions.exists():
            self.fields['subject'].disabled = True
            self.fields['subject'].help_text = (
                'Không thể đổi môn học vì công việc đã có buổi học.'
            )

    def clean_estimated_duration(self):
        duration = self.cleaned_data.get('estimated_duration')
        if duration is not None and duration <= 0:
            raise forms.ValidationError(
                'Thời lượng dự kiến phải lớn hơn 0 phút.'
            )
        return duration


class StudyAvailabilityForm(forms.ModelForm):
    class Meta:
        model = StudyAvailability
        fields = ['weekday', 'start_time', 'end_time']
        labels = {
            'weekday': 'Ngày trong tuần',
            'start_time': 'Giờ bắt đầu rảnh',
            'end_time': 'Giờ kết thúc rảnh',
        }
        widgets = {
            'weekday': forms.Select(attrs={'class': 'form-control'}),
            'start_time': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time'
            }),
            'end_time': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time'
            }),
        }

    def clean(self):
        cleaned_data = super().clean()
        start_time = cleaned_data.get('start_time')
        end_time = cleaned_data.get('end_time')

        if start_time and end_time and end_time <= start_time:
            raise forms.ValidationError(
                'Giờ kết thúc phải sau giờ bắt đầu.'
            )
        return cleaned_data


class StudySessionFeedbackForm(forms.Form):
    RATING_CHOICES = [
        (1, '1 - Chưa hiểu bài'),
        (2, '2 - Hiểu rất ít'),
        (3, '3 - Hiểu một phần'),
        (4, '4 - Hiểu khá tốt'),
        (5, '5 - Đã hiểu bài'),
    ]

    understanding_rating = forms.TypedChoiceField(
        choices=RATING_CHOICES,
        coerce=int,
        label='Mức độ hiểu bài',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    notes = forms.CharField(
        required=False,
        label='Ghi chú sau buổi học',
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Bạn đã học được gì? Phần nào còn khó hiểu?'
        })
    )
