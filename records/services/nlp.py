import re

DEFAULT_ABBREVIATIONS = {
    "bp": "blood pressure",
    "hr": "heart rate",
    "rr": "respiratory rate",
    "temp": "temperature",
    "sob": "shortness of breath",
    "h/o": "history of",
    "c/o": "complains of",
    "wbc": "white blood cell",
    "r/o": "rule out",
    "dm": "diabetes mellitus",
    "htn": "hypertension",
    "prn": "as needed",
}

SYMPTOMS = {
    "fever", "pain", "cough", "headache", "nausea", "vomiting",
    "dizziness", "fatigue", "chest pain", "shortness of breath",
    "abdominal pain", "sore throat", "weakness",
}

DIAGNOSES = {
    "hypertension", "diabetes", "asthma", "infection", "pneumonia",
    "migraine", "anemia", "dehydration", "bronchitis",
}

DRUGS = {
    "paracetamol", "ibuprofen", "amoxicillin", "metformin",
    "aspirin", "azithromycin", "omeprazole", "cetirizine",
}

VITAL_PATTERNS = {
    "blood_pressure": r"(?:blood pressure|bp)\s*(\d{2,3}/\d{2,3})",
    "heart_rate": r"(?:heart rate|hr)\s*(\d{2,3})",
    "temperature": r"(?:temperature|temp)\s*(\d{2,3}(?:\.\d+)?)",
    "respiratory_rate": r"(?:respiratory rate|rr)\s*(\d{1,3})",
}


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def expand_abbreviations(text: str, extra_vocab=None) -> str:
    vocab = dict(DEFAULT_ABBREVIATIONS)
    if extra_vocab:
        vocab.update(extra_vocab)

    for term, replacement in sorted(vocab.items(), key=lambda x: -len(x[0])):
        pattern = r"\b" + re.escape(term) + r"\b"
        text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)

    return text


def restore_punctuation(text: str) -> str:
    text = normalize_text(text)
    if not text:
        return text
    if text[-1] not in ".!?":
        text += "."
    return text[0].upper() + text[1:]


def extract_entities(text: str) -> dict:
    lower = text.lower()

    vitals = {}
    for key, pattern in VITAL_PATTERNS.items():
        match = re.search(pattern, lower)
        if match:
            vitals[key] = match.group(1)

    return {
        "symptoms": sorted([s for s in SYMPTOMS if s in lower]),
        "diagnoses": sorted([d for d in DIAGNOSES if d in lower]),
        "drugs": sorted([d for d in DRUGS if d in lower]),
        "vitals": vitals,
    }


def build_structured_note(text: str) -> dict:
    entities = extract_entities(text)

    return {
        "format": "SOAP",
        "subjective": {
            "chief_complaint": ", ".join(entities["symptoms"]) or "Not clearly detected",
            "history_of_present_illness": text,
        },
        "objective": {
            "vitals": entities.get("vitals", {}),
            "detected_medications": entities["drugs"],
        },
        "assessment": {
            "possible_diagnoses": entities["diagnoses"] or ["Needs doctor review"],
        },
        "plan": {
            "recommendation": "Doctor review required before final approval.",
            "follow_up": "As advised by doctor.",
        },
        "entities": entities,
        "full_text": text,
    }

def estimate_confidence(text: str) -> float:
    if not text:
        return 0.0

    words = text.split()
    medical_hits = len(extract_entities(text)["symptoms"]) + len(extract_entities(text)["diagnoses"]) + len(extract_entities(text)["drugs"])
    length_score = min(len(words) / 80 * 40, 40)
    entity_score = min(medical_hits * 10, 40)
    punctuation_score = 20 if text[-1] in ".!?" else 5

    return round(min(length_score + entity_score + punctuation_score, 99), 2)