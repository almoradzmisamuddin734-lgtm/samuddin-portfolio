from django import forms
from .models import ContactMessage


class ContactForm(forms.ModelForm):
    """Validated contact form for visitor inquiries."""

    class Meta:
        model = ContactMessage
        fields = ["name", "email", "subject", "message"]
        widgets = {
            "name": forms.TextInput(
                attrs={
                    "placeholder": "Your full name",
                    "autocomplete": "name",
                    "aria-label": "Your full name",
                }
            ),
            "email": forms.EmailInput(
                attrs={
                    "placeholder": "you@example.com",
                    "autocomplete": "email",
                    "aria-label": "Your email address",
                }
            ),
            "subject": forms.TextInput(
                attrs={
                    "placeholder": "What is this regarding? (Optional)",
                    "aria-label": "Subject",
                }
            ),
            "message": forms.Textarea(
                attrs={
                    "placeholder": "Write your message here...",
                    "rows": 5,
                    "aria-label": "Your message",
                }
            ),
        }

    def clean_name(self):
        name = (self.cleaned_data.get("name") or "").strip()
        if len(name) < 2:
            raise forms.ValidationError("Please enter your name (at least 2 characters).")
        return name

    def clean_message(self):
        message = (self.cleaned_data.get("message") or "").strip()
        if len(message) < 10:
            raise forms.ValidationError(
                "Please write a message of at least 10 characters."
            )
        return message
