from .nlp import build_structured_note


def structure_clinical_document(cleaned_text: str) -> dict:
    return build_structured_note(cleaned_text)