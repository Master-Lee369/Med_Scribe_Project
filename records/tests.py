from django.contrib.auth.models import User
from django.test import TestCase
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from .models import AudioRecord
from .services.nlp import expand_abbreviations, build_structured_note


class NLPTests(TestCase):
    def test_abbreviation_expansion(self):
        text = expand_abbreviations("pt has bp and sob")
        self.assertIn("blood pressure", text.lower())
        self.assertIn("shortness of breath", text.lower())

    def test_structured_note(self):
        note = build_structured_note("Patient has fever and cough. Paracetamol given.")
        self.assertEqual(note["format"], "SOAP")
        self.assertIn("fever", note["entities"]["symptoms"])


class AccessControlTests(TestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username="doctor1", password="pass12345")
        self.user2 = User.objects.create_user(username="doctor2", password="pass12345")

        fake_audio = SimpleUploadedFile("test.wav", b"fake audio", content_type="audio/wav")

        self.record = AudioRecord.objects.create(
            patient_name="Patient A",
            doctor=self.user1,
            audio_file=fake_audio,
            cleaned_transcript="Patient has fever.",
            structured_note={},
            status="transcribed",
        )

    def test_owner_can_view_record(self):
        self.client.login(username="doctor1", password="pass12345")
        response = self.client.get(reverse("record_detail", args=[self.record.pk]))
        self.assertEqual(response.status_code, 200)

    def test_other_user_cannot_view_record(self):
        self.client.login(username="doctor2", password="pass12345")
        response = self.client.get(reverse("record_detail", args=[self.record.pk]))
        self.assertEqual(response.status_code, 403)

    def test_other_user_cannot_download_pdf(self):
        self.client.login(username="doctor2", password="pass12345")
        response = self.client.get(reverse("download_pdf", args=[self.record.pk]))
        self.assertEqual(response.status_code, 403)