from django.contrib.auth.models import User
from django.db import models


class DoctorProfile(models.Model):
    ROLE_CHOICES = [
        ("doctor", "Doctor"),
        ("transcriptionist", "Transcriptionist"),
        ("admin", "Admin"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=30, choices=ROLE_CHOICES, default="doctor")
    full_name = models.CharField(max_length=150, blank=True)
    specialization = models.CharField(max_length=150, blank=True)
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} - {self.role}"


class AudioRecord(models.Model):
    STATUS_CHOICES = [
        ("uploaded", "Uploaded"),
        ("processing", "Processing"),
        ("transcribed", "Transcribed"),
        ("reviewed", "Reviewed"),
        ("failed", "Failed"),
    ]

    SOURCE_CHOICES = [
        ("microphone", "Microphone"),
        ("upload", "Upload"),
    ]

    patient_name = models.CharField(max_length=150)
    doctor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="records")
    audio_file = models.FileField(upload_to="audio/")
    source_type = models.CharField(max_length=20, choices=SOURCE_CHOICES, default="upload")
    language = models.CharField(max_length=20, default="en-US")

    raw_transcript = models.TextField(blank=True)
    cleaned_transcript = models.TextField(blank=True)
    structured_note = models.JSONField(default=dict, blank=True)

    confidence_score = models.FloatField(default=0.0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="uploaded")
    approved = models.BooleanField(default=False)
    error_message = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def is_owner(self, user):
        return user.is_authenticated and (user.is_superuser or self.doctor == user)

    def __str__(self):
        return f"{self.patient_name} - {self.created_at:%Y-%m-%d}"


class MedicalVocabulary(models.Model):
    term = models.CharField(max_length=150, unique=True)
    replacement = models.CharField(max_length=255)
    category = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return self.term


class ActivityLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    record = models.ForeignKey(AudioRecord, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=100)
    details = models.TextField(blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.action} - {self.created_at:%Y-%m-%d %H:%M}"