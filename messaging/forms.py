from django import forms
from .models import Message


class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ['content', 'attachment']
        widgets = {
            'content': forms.Textarea(attrs={
                'rows': 4,
                'class': 'form-control',
                'placeholder': 'Type your message here...',
                'required': True,
            }),
            'attachment': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
            }),
        }
        labels = {
            'content': 'Message',
            'attachment': 'Attach Image (Optional)',
        }

    def clean_content(self):
        content = self.cleaned_data.get('content')
        if content:
            content = content.strip()
            if len(content) < 1:
                raise forms.ValidationError("Message cannot be empty.")
            if len(content) > 5000:
                raise forms.ValidationError("Message is too long (max 5000 characters).")
        return content