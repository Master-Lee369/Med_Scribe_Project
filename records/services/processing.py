from .nlp import expand_abbreviations, estimate_confidence, restore_punctuation
from .structuring import structure_clinical_document
from .transcription import transcribe_audio
from records.models import MedicalVocabulary


def process_audio_record(record):
    record.status = "processing"
    record.save(update_fields=["status"])

    try:
        raw_text = transcribe_audio(record.audio_file.path, language=record.language)

        extra_vocab = {
            item.term.lower(): item.replacement
            for item in MedicalVocabulary.objects.all()
        }

        cleaned_text = restore_punctuation(
            expand_abbreviations(raw_text, extra_vocab=extra_vocab)
        )

        record.raw_transcript = raw_text
        record.cleaned_transcript = cleaned_text
        record.structured_note = structure_clinical_document(cleaned_text)
        record.confidence_score = estimate_confidence(cleaned_text)
        record.status = "transcribed"
        record.error_message = ""

    except Exception as exc:
        record.status = "failed"
        record.error_message = str(exc)

    record.save()
    return record