import tempfile
import uuid
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.utils import timezone

from apps.evidence.models import EvidenceAsset, EvidenceSupersession


class EvidenceAssetSupersessionTests(TestCase):
    def setUp(self):
        self.media_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.media_dir.cleanup)
        self.settings_override = override_settings(MEDIA_ROOT=self.media_dir.name)
        self.settings_override.enable()
        self.addCleanup(self.settings_override.disable)
        self.user = get_user_model().objects.create_user(
            username="supersession-owner", password="test-password"
        )
        self.client.force_login(self.user)
        self.project_id = uuid.uuid4()
        response = self.register(b"original controlled report")
        self.assertEqual(response.status_code, 201)
        self.original_id = response.json()["evidence"]["evidence_asset_id"]

    def register(self, content, *, project_id=None):
        return self.client.post("/api/evidence/", {
            "project_id": str(project_id or self.project_id),
            "file": SimpleUploadedFile("evidence.pdf", content, content_type="application/pdf"),
            "source_device_or_import_method": "Supersession test",
        })

    def replace(self, original_id, content=b"replacement controlled report", reason="Corrected report issued."):
        return self.client.post(
            f"/api/evidence/{original_id}/replace/",
            {
                "file": SimpleUploadedFile("replacement.pdf", content, content_type="application/pdf"),
                "reason": reason,
                "source_device_or_import_method": "Replacement upload",
            },
        )

    def test_replacement_creates_new_asset_and_preserves_original_file_and_hash(self):
        original = EvidenceAsset.objects.get(pk=self.original_id)
        original_hash = original.content_hash
        response = self.replace(self.original_id)
        self.assertEqual(response.status_code, 201)
        payload = response.json()
        replacement_data = payload["replacement_evidence"]
        replacement = EvidenceAsset.objects.get(pk=replacement_data["evidence_asset_id"])
        event = EvidenceSupersession.objects.get(pk=payload["supersession"]["evidence_supersession_id"])

        self.assertNotEqual(str(replacement.pk), self.original_id)
        self.assertEqual(replacement.project_id, original.project_id)
        self.assertNotEqual(replacement.content_hash, original_hash)
        self.assertEqual(EvidenceAsset.objects.count(), 2)
        self.assertEqual(EvidenceSupersession.objects.count(), 1)
        self.assertEqual(event.original_asset_id, original.pk)
        self.assertEqual(event.replacement_asset_id, replacement.pk)
        self.assertEqual(event.superseded_by, self.user)
        self.assertEqual(event.reason, "Corrected report issued.")
        self.assertTrue(event.occurred_at)
        self.assertTrue(event.recorded_at)

        original_detail = self.client.get(f"/api/evidence/{self.original_id}/").json()["evidence"]
        replacement_detail = self.client.get(f"/api/evidence/{replacement.pk}/").json()["evidence"]
        self.assertEqual(original_detail["lifecycle_status"], "superseded")
        self.assertEqual(original_detail["superseded_by_asset_id"], str(replacement.pk))
        self.assertEqual(replacement_detail["lifecycle_status"], "registered")
        self.assertEqual(replacement_detail["supersedes_asset_id"], self.original_id)

        original_download = self.client.get(f"/api/evidence/{self.original_id}/download/")
        replacement_download = self.client.get(f"/api/evidence/{replacement.pk}/download/")
        self.assertEqual(original_download.status_code, 200)
        self.assertEqual(b"".join(original_download.streaming_content), b"original controlled report")
        self.assertEqual(replacement_download.status_code, 200)
        self.assertEqual(b"".join(replacement_download.streaming_content), b"replacement controlled report")

    def test_replacement_chain_preserves_each_asset_and_supersession_event(self):
        second_response = self.replace(self.original_id, b"revision B", "Revision B replaces A.")
        self.assertEqual(second_response.status_code, 201)
        second_id = second_response.json()["replacement_evidence"]["evidence_asset_id"]
        third_response = self.replace(second_id, b"revision C", "Revision C replaces B.")
        self.assertEqual(third_response.status_code, 201)
        third_id = third_response.json()["replacement_evidence"]["evidence_asset_id"]

        self.assertEqual(EvidenceAsset.objects.count(), 3)
        self.assertEqual(EvidenceSupersession.objects.count(), 2)
        self.assertEqual(
            EvidenceAsset.objects.get(pk=self.original_id).superseded_by_asset_id,
            uuid.UUID(second_id),
        )
        self.assertEqual(
            EvidenceAsset.objects.get(pk=second_id).superseded_by_asset_id,
            uuid.UUID(third_id),
        )
        self.assertEqual(EvidenceAsset.objects.get(pk=third_id).lifecycle_status, "registered")
        for asset_id in [self.original_id, second_id, third_id]:
            detail = self.client.get(f"/api/evidence/{asset_id}/")
            self.assertEqual(detail.status_code, 200)
            self.assertTrue(detail.json()["evidence"]["integrity"]["matches"])

    def test_already_superseded_original_cannot_be_replaced_again(self):
        first = self.replace(self.original_id)
        self.assertEqual(first.status_code, 201)
        count_before = EvidenceAsset.objects.count()
        second = self.replace(self.original_id, b"branch attempt")
        self.assertEqual(second.status_code, 400)
        self.assertIn("already been superseded", second.json()["detail"])
        self.assertEqual(EvidenceAsset.objects.count(), count_before)
        self.assertEqual(EvidenceSupersession.objects.count(), 1)

    def test_supersession_reason_is_mandatory_and_empty_upload_is_rejected(self):
        missing_reason = self.replace(self.original_id, reason=" ")
        self.assertEqual(missing_reason.status_code, 400)
        self.assertEqual(EvidenceAsset.objects.count(), 1)
        missing_file = self.client.post(
            f"/api/evidence/{self.original_id}/replace/",
            {"reason": "Replacement file missing."},
        )
        self.assertEqual(missing_file.status_code, 400)
        self.assertEqual(EvidenceAsset.objects.count(), 1)

    def test_supersession_event_cannot_be_edited_or_deleted(self):
        response = self.replace(self.original_id)
        event_id = response.json()["supersession"]["evidence_supersession_id"]
        event = EvidenceSupersession.objects.get(pk=event_id)
        event.reason = "Altered reason"
        with self.assertRaises(ValidationError):
            event.save()
        with self.assertRaises(ValidationError):
            event.delete()

    def test_history_query_distinguishes_as_known_then_from_as_now_understood(self):
        response = self.replace(self.original_id)
        event = EvidenceSupersession.objects.get(
            pk=response.json()["supersession"]["evidence_supersession_id"]
        )
        # Arrange a back-entered event: it occurred before it was recorded.
        recorded_at = timezone.now()
        occurred_at = recorded_at - timedelta(seconds=10)
        EvidenceAsset.objects.filter(pk=self.original_id).update(
            uploaded_at=occurred_at - timedelta(seconds=10)
        )
        EvidenceSupersession.objects.filter(pk=event.pk).update(
            occurred_at=occurred_at,
            recorded_at=recorded_at,
        )
        query_time = occurred_at + timedelta(seconds=2)

        known_then = self.client.get(
            f"/api/evidence/{self.original_id}/history/",
            {"at": query_time.isoformat(), "view": "as_known_then"},
        )
        understood_now = self.client.get(
            f"/api/evidence/{self.original_id}/history/",
            {"at": query_time.isoformat(), "view": "as_now_understood"},
        )
        self.assertEqual(known_then.status_code, 200)
        self.assertEqual(known_then.json()["state_at"], "registered")
        self.assertIsNone(known_then.json()["superseded_by_asset_id"])
        self.assertEqual(understood_now.status_code, 200)
        self.assertEqual(understood_now.json()["state_at"], "superseded")
        self.assertEqual(
            understood_now.json()["superseded_by_asset_id"],
            response.json()["replacement_evidence"]["evidence_asset_id"],
        )

    def test_invalid_history_query_is_rejected(self):
        response = self.client.get(
            f"/api/evidence/{self.original_id}/history/",
            {"at": "not-a-datetime", "view": "latest"},
        )
        self.assertEqual(response.status_code, 400)

    def test_supersession_cannot_cross_project_boundaries(self):
        other_project_asset = self.register(b"other project asset", project_id=uuid.uuid4())
        self.assertEqual(other_project_asset.status_code, 201)
        other_id = other_project_asset.json()["evidence"]["evidence_asset_id"]
        original = EvidenceAsset.objects.get(pk=self.original_id)
        other = EvidenceAsset.objects.get(pk=other_id)
        with self.assertRaises(ValidationError):
            EvidenceSupersession(
                original_asset=original,
                replacement_asset=other,
                superseded_by=self.user,
                reason="Invalid cross-project replacement.",
                occurred_at=timezone.now(),
            ).save()
        self.assertEqual(EvidenceSupersession.objects.count(), 0)

