
from django import forms
from .models import Note


class NoteForm(forms.ModelForm):

    class Meta:
        model = Note
        fields = ['title', 'content']

        labels = {
            'title': 'Tiêu đề ghi chú',
            'content': 'Nội dung ghi chú',
        }

        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nhập tiêu đề ghi chú...',
            }),

            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 7,
                'placeholder': 'Nhập nội dung ghi chú...',
            }),
        }

    def clean_title(self):
        title = self.cleaned_data.get('title', '').strip()

        if not title:
            raise forms.ValidationError(
                'Vui lòng nhập tiêu đề ghi chú.'
            )

        return title

    def clean_content(self):
        content = self.cleaned_data.get('content', '').strip()

        if not content:
            raise forms.ValidationError(
                'Vui lòng nhập nội dung ghi chú.'
            )

        return content
