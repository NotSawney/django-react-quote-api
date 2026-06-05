from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework import status
from rest_framework.test import APITestCase

from .models import QuoteRequest


class QuoteRequestAPITests(APITestCase):
    url = "/api/quotes/"

    def _valid_payload(self, **overrides):
        data = {
            "full_name": "Marie Dubois",
            "email": "marie@example.com",
            "service_type": "certified",
            "source_language": "French",
            "target_language": "English",
            "message": "Birth certificate, ~300 words, needed for a visa application.",
        }
        data.update(overrides)
        return data

    def test_create_quote_without_file(self):
        resp = self.client.post(self.url, self._valid_payload())
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        self.assertEqual(QuoteRequest.objects.count(), 1)
        quote = QuoteRequest.objects.get()
        self.assertEqual(quote.status, QuoteRequest.Status.NEW)  # never client-set
        self.assertEqual(resp.data["service_type_display"], "Certified translation")

    def test_create_quote_with_valid_file(self):
        upload = SimpleUploadedFile(
            "source.txt", b"Bonjour le monde", content_type="text/plain"
        )
        payload = self._valid_payload(message="", document=upload)
        resp = self.client.post(self.url, payload, format="multipart")
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        self.assertTrue(QuoteRequest.objects.get().document.name.endswith(".txt"))

    def test_rejects_disallowed_file_extension(self):
        upload = SimpleUploadedFile(
            "malware.exe", b"MZ...", content_type="application/octet-stream"
        )
        payload = self._valid_payload(message="", document=upload)
        resp = self.client.post(self.url, payload, format="multipart")
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("document", resp.data)

    def test_rejects_same_source_and_target_language(self):
        resp = self.client.post(
            self.url, self._valid_payload(source_language="English", target_language="english")
        )
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("target_language", resp.data)

    def test_requires_message_or_document(self):
        resp = self.client.post(self.url, self._valid_payload(message=""))
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)

    def test_status_is_read_only_from_public_form(self):
        resp = self.client.post(self.url, self._valid_payload(status="won"))
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        self.assertEqual(QuoteRequest.objects.get().status, QuoteRequest.Status.NEW)
