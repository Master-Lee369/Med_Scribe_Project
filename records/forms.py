from django import forms
from .models import AudioRecord, MedicalVocabulary
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class AudioUploadForm(forms.ModelForm):
    class Meta:
        model = AudioRecord
        fields = ["patient_name", "audio_file", "source_type", "language"]
        widgets = {
            "patient_name": forms.TextInput(attrs={"class": "form-control"}),
            "audio_file": forms.ClearableFileInput(attrs={"class": "form-control"}),
            "source_type": forms.Select(attrs={"class": "form-control"}),
            "language": forms.TextInput(attrs={"class": "form-control"}),
        }


class TranscriptEditForm(forms.ModelForm):
    class Meta:
        model = AudioRecord
        fields = ["cleaned_transcript", "approved"]
        widgets = {
            "cleaned_transcript": forms.Textarea(attrs={"rows": 14, "class": "form-control"}),
        }


class MedicalVocabularyForm(forms.ModelForm):
    class Meta:
        model = MedicalVocabulary
        fields = ["term", "replacement", "category"]
        widgets = {
            "term": forms.TextInput(attrs={"class": "form-control"}),
            "replacement": forms.TextInput(attrs={"class": "form-control"}),
            "category": forms.TextInput(attrs={"class": "form-control"}),
        }
    
class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={"class": "form-control"}))

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]
        widgets = {
            "username": forms.TextInput(attrs={"class": "form-control"}),
        }