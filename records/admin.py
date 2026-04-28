from django.contrib import admin
from .models import DoctorProfile, AudioRecord, MedicalVocabulary, ActivityLog


@admin.register(DoctorProfile)
class DoctorProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "specialization", "is_active", "updated_at")
    list_filter = ("role", "is_active")
    search_fields = ("user__username", "full_name", "specialization")


@admin.register(AudioRecord)
class AudioRecordAdmin(admin.ModelAdmin):
    list_display = ("patient_name", "doctor", "source_type", "status", "confidence_score", "approved", "created_at")
    list_filter = ("status", "approved", "source_type", "language")
    search_fields = ("patient_name", "doctor__username", "raw_transcript", "cleaned_transcript")
    readonly_fields = ("raw_transcript", "cleaned_transcript", "structured_note", "confidence_score", "created_at", "updated_at")


@admin.register(MedicalVocabulary)
class MedicalVocabularyAdmin(admin.ModelAdmin):
    list_display = ("term", "replacement", "category")
    search_fields = ("term", "replacement", "category")


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ("user", "action", "created_at")
    list_filter = ("action", "created_at")
    search_fields = ("user__username", "action", "details")