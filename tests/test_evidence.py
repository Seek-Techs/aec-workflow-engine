import hashlib
import tempfile
import uuid
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from apps.evidence.models import EvidenceAsset
from apps.evidence.services import verify_evidence_integrity

class EvidenceAssetApiTests(TestCase):
    def setUp(self):
        self.media_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.media_dir.cleanup)
        self.settings_override = override_settings(MEDIA_ROOT=self.media_dir.name)
        self.settings_override.enable()
        self.addCleanup(self.settings_override.disable)
        self.user = get_user_model().objects.create_user(username="evidence-uploader", password="test-password")
        self.client.force_login(self.user)
        self.project_id = uuid.uuid4()

    def register(self, content=b"controlled engineering evidence"):
        upload = SimpleUploadedFile("site-report.pdf", content, content_type="application/pdf")
        return self.client.post("/api/evidence/", {
            "project_id": str(self.project_id), "file": upload,
            "source_device_or_import_method": "Test upload",
            "provenance_trust_level": "self_reported",
        })

    def test_registration_records_sha256_and_provenance(self):
        content = b"original evidence bytes"
        response = self.register(content)
        self.assertEqual(response.status_code, 201)
        payload = response.json()["evidence"]
        self.assertEqual(payload["content_hash"], hashlib.sha256(content).hexdigest())
        self.assertEqual(payload["hash_algorithm"], "SHA-256")
        self.assertEqual(payload["provenance_trust_level"], "self_reported")
        self.assertEqual(payload["integrity"]["status"], "verified")
        asset = EvidenceAsset.objects.get(evidence_asset_id=payload["evidence_asset_id"])
        self.assertEqual(asset.uploaded_by, self.user)
        self.assertEqual(asset.project_id, self.project_id)
        self.assertEqual(asset.file_size, len(content))
        self.assertTrue(asset.storage_object_key.startswith(f"evidence/{self.project_id}/"))

    def test_metadata_retrieval_rechecks_stored_file_hash(self):
        response = self.register()
        evidence_id = response.json()["evidence"]["evidence_asset_id"]
        retrieved = self.client.get(f"/api/evidence/{evidence_id}/")
        self.assertEqual(retrieved.status_code, 200)
        self.assertTrue(retrieved.json()["evidence"]["integrity"]["matches"])

    def test_altered_stored_file_is_detected_and_not_downloaded(self):
        response = self.register(b"original")
        evidence_id = response.json()["evidence"]["evidence_asset_id"]
        asset = EvidenceAsset.objects.get(evidence_asset_id=evidence_id)
        with asset.file.storage.open(asset.storage_object_key, "wb") as stored_file:
            stored_file.write(b"altered")
        integrity = verify_evidence_integrity(asset)
        self.assertEqual(integrity["status"], "mismatch")
        self.assertFalse(integrity["matches"])
        self.assertEqual(self.client.get(f"/api/evidence/{evidence_id}/").status_code, 409)
        self.assertEqual(self.client.get(f"/api/evidence/{evidence_id}/download/").status_code, 409)

    def test_verified_download_returns_original_bytes_as_attachment(self):
        content = b"downloadable evidence bytes"
        response = self.register(content)
        evidence_id = response.json()["evidence"]["evidence_asset_id"]
        download = self.client.get(f"/api/evidence/{evidence_id}/download/")
        self.assertEqual(download.status_code, 200)
        self.assertEqual(b"".join(download.streaming_content), content)
        self.assertEqual(download["X-Content-Type-Options"], "nosniff")
        self.assertIn("attachment", download["Content-Disposition"])

    def test_empty_file_is_rejected(self):
        response = self.register(b"")
        self.assertEqual(response.status_code, 400)
        self.assertFalse(EvidenceAsset.objects.exists())

    def test_invalid_project_identifier_is_rejected(self):
        response = self.client.post("/api/evidence/", {
            "project_id": "not-a-uuid", "file": SimpleUploadedFile("a.txt", b"x")
        })
        self.assertEqual(response.status_code, 400)

    def test_client_cannot_claim_independent_provenance_verification(self):
        response = self.client.post("/api/evidence/", {
            "project_id": str(self.project_id),
            "file": SimpleUploadedFile("report.pdf", b"evidence"),
            "provenance_trust_level": "independently_verified",
        })
        self.assertEqual(response.status_code, 400)

    def test_registration_record_cannot_be_updated_or_deleted(self):
        response = self.register()
        asset = EvidenceAsset.objects.get(evidence_asset_id=response.json()["evidence"]["evidence_asset_id"])
        asset.file_name = "changed.pdf"
        with self.assertRaises(ValidationError):
            asset.save()
        with self.assertRaises(ValidationError):
            asset.delete()

    def test_other_non_staff_user_cannot_retrieve_asset(self):
        response = self.register()
        evidence_id = response.json()["evidence"]["evidence_asset_id"]
        other_user = get_user_model().objects.create_user(username="other-user", password="test-password")
        self.client.force_login(other_user)
        self.assertEqual(self.client.get(f"/api/evidence/{evidence_id}/").status_code, 404)

    def test_unauthenticated_user_cannot_register_or_retrieve(self):
        self.client.logout()
        self.assertEqual(self.client.post("/api/evidence/", {}).status_code, 401)
        self.assertEqual(self.client.get(f"/api/evidence/{uuid.uuid4()}/").status_code, 401)
