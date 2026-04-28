import json

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render

from .forms import AudioUploadForm, MedicalVocabularyForm, TranscriptEditForm
from .models import ActivityLog, AudioRecord, MedicalVocabulary
from .services.nlp import estimate_confidence
from .services.processing import process_audio_record
from .services.reports import generate_docx, generate_pdf
from .services.structuring import structure_clinical_document
from .utils import log_activity, require_record_access
from django.contrib.auth import login
from .forms import RegisterForm


def visible_records_for(user):
    qs = AudioRecord.objects.select_related("doctor").order_by("-created_at")
    if user.is_superuser:
        return qs
    return qs.filter(doctor=user)


@login_required
def dashboard(request):
    records = visible_records_for(request.user)

    stats = {
        "total": records.count(),
        "uploaded": records.filter(status="uploaded").count(),
        "processing": records.filter(status="processing").count(),
        "transcribed": records.filter(status="transcribed").count(),
        "reviewed": records.filter(status="reviewed").count(),
        "approved": records.filter(approved=True).count(),
        "failed": records.filter(status="failed").count(),
    }

    return render(request, "records/dashboard.html", {"records": records, "stats": stats})


@login_required
def upload_record(request):
    if request.method == "POST":
        form = AudioUploadForm(request.POST, request.FILES)

        if form.is_valid():
            record = form.save(commit=False)
            record.doctor = request.user
            record.status = "uploaded"
            record.save()

            log_activity(
                request,
                "UPLOAD_RECORD",
                f"Audio uploaded for patient {record.patient_name}",
                record,
            )

            process_audio_record(record)

            log_activity(
                request,
                "TRANSCRIBE_RECORD",
                f"Audio processed for patient {record.patient_name}",
                record,
            )

            messages.success(request, "Audio uploaded and processed successfully.")
            return redirect("record_detail", pk=record.pk)

    else:
        form = AudioUploadForm()

    return render(request, "records/upload.html", {"form": form})


@login_required
def record_detail(request, pk):
    record = get_object_or_404(AudioRecord, pk=pk)

    forbidden = require_record_access(request, record)
    if forbidden:
        return forbidden

    log_activity(request, "VIEW_RECORD", f"Viewed patient record {record.pk}", record)

    structured_json = json.dumps(record.structured_note or {}, indent=2)
    return render(request, "records/detail.html", {
        "record": record,
        "structured_json": structured_json,
    })


@login_required
def edit_record(request, pk):
    record = get_object_or_404(AudioRecord, pk=pk)

    forbidden = require_record_access(request, record)
    if forbidden:
        return forbidden

    if request.method == "POST":
        form = TranscriptEditForm(request.POST, instance=record)

        if form.is_valid():
            updated_record = form.save(commit=False)
            updated_record.structured_note = structure_clinical_document(
                updated_record.cleaned_transcript
            )
            updated_record.confidence_score = estimate_confidence(
                updated_record.cleaned_transcript
            )
            updated_record.status = "reviewed" if updated_record.approved else "transcribed"
            updated_record.save()

            log_activity(
                request,
                "EDIT_RECORD",
                f"Edited patient record {record.pk}",
                record,
            )

            messages.success(request, "Record updated successfully.")
            return redirect("record_detail", pk=record.pk)

    else:
        form = TranscriptEditForm(instance=record)

    return render(request, "records/edit.html", {"form": form, "record": record})


@login_required
def approve_record(request, pk):
    record = get_object_or_404(AudioRecord, pk=pk)

    forbidden = require_record_access(request, record)
    if forbidden:
        return forbidden

    record.approved = True
    record.status = "reviewed"
    record.save(update_fields=["approved", "status"])

    log_activity(request, "APPROVE_RECORD", f"Approved record {record.pk}", record)

    messages.success(request, "Record approved.")
    return redirect("record_detail", pk=record.pk)


@login_required
def vocabulary_list(request):
    vocab = MedicalVocabulary.objects.all().order_by("term")
    return render(request, "records/vocabulary_list.html", {"vocab": vocab})


@login_required
def vocabulary_add(request):
    if not request.user.is_superuser:
        return HttpResponseForbidden("Only admin users can manage vocabulary.")

    if request.method == "POST":
        form = MedicalVocabularyForm(request.POST)
        if form.is_valid():
            form.save()
            log_activity(request, "ADD_VOCABULARY", "Added medical vocabulary")
            messages.success(request, "Vocabulary added.")
            return redirect("vocabulary_list")
    else:
        form = MedicalVocabularyForm()

    return render(request, "records/vocabulary_form.html", {"form": form})


@login_required
def logs(request):
    if not request.user.is_superuser:
        return HttpResponseForbidden("Only admin users can view logs.")

    items = ActivityLog.objects.select_related("user", "record").order_by("-created_at")
    return render(request, "records/logs.html", {"items": items})


@login_required
def download_pdf(request, pk):
    record = get_object_or_404(AudioRecord, pk=pk)

    forbidden = require_record_access(request, record)
    if forbidden:
        return forbidden

    log_activity(request, "DOWNLOAD_PDF", f"Downloaded PDF for record {record.pk}", record)

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="record_{record.pk}.pdf"'
    generate_pdf(response, record)
    return response


@login_required
def download_docx(request, pk):
    record = get_object_or_404(AudioRecord, pk=pk)

    forbidden = require_record_access(request, record)
    if forbidden:
        return forbidden

    log_activity(request, "DOWNLOAD_DOCX", f"Downloaded DOCX for record {record.pk}", record)

    buffer = generate_docx(record)
    response = HttpResponse(
        buffer.getvalue(),
        content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )
    response["Content-Disposition"] = f'attachment; filename="record_{record.pk}.docx"'
    return response



def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Registration successful. You are now logged in.")
            return redirect("dashboard")
    else:
        form = RegisterForm()

    return render(request, "registration/register.html", {"form": form})