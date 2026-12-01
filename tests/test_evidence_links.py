import tempfile
import uuid
from django.utils import timezone

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings

from apps.evidence.models import EvidenceAsset, EvidenceLink, EvidenceLinkWithdrawal
from apps.evidence.services import create_evidence_link, withdraw_evidence_link


class EvidenceLinkApiTests(TestCase):
    def setUp(self):
        self.media_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.media_dir.cleanup)
        self.settings_override = override_settings(MEDIA_ROOT=self.media_dir.name)
        self.settings_override.enable()
        self.addCleanup(self.settings_override.disable)
        self.user = get_user_model().objects.create_user(
            username="link-owner", password="test-password"
        )
        self.client.force_login(self.user)
        self.project_id = uuid.uuid4()
        upload = SimpleUploadedFile(
            "inspection-photo.jpg", b"original evidence bytes", content_type="image/jpeg"
        )
        response = self.client.post("/api/evidence/", {
            "project_id": str(self.project_id), "file": upload,
            "source_device_or_import_method": "EvidenceLink test",
        })
        self.assertEqual(response.status_code, 201)
        self.asset_id = response.json()["evidence"]["evidence_asset_id"]
        self.asset = EvidenceAsset.objects.get(pk=self.asset_id)

    def create_link(self, *, target_type="InspectionItem", purpose="supports"):
        return self.client.post(
            f"/api/evidence/{self.asset_id}/links/create/",
            {
                "target_type": target_type,
                "target_record_id": str(uuid.uuid4()),
                "target_revision_id": str(uuid.uuid4()),
                "purpose": purpose,
            },
        )

    def test_one_asset_can_be_linked_to_multiple_distinct_target_revisions(self):
        first = self.create_link(target_type="InspectionItem", purpose="supports")
        second = self.create_link(target_type="Observation", purpose="context")
        self.assertEqual(first.status_code, 201)
        self.assertEqual(second.status_code, 201)
        self.assertEqual(EvidenceAsset.objects.count(), 1)
        self.assertEqual(EvidenceLink.objects.count(), 2)
        self.assertEqual(first.json()["evidence_link"]["evidence_asset_id"], self.asset_id)
        self.assertNotEqual(
            first.json()["evidence_link"]["evidence_link_id"],
            second.json()["evidence_link"]["evidence_link_id"],
        )

    def test_link_captures_exact_target_purpose_creator_and_creation_time(self):
        response = self.create_link(target_type="TestRecord", purpose="contradicts")
        self.assertEqual(response.status_code, 201)
        payload = response.json()["evidence_link"]
        self.assertEqual(payload["target_type"], "TestRecord")
        self.assertEqual(payload["purpose"], "contradicts")
        self.assertTrue(payload["target_record_id"])
        self.assertTrue(payload["target_revision_id"])
        self.assertEqual(payload["created_by_id"], self.user.pk)
        self.assertTrue(payload["created_at"])
        self.assertEqual(payload["status"], "active")

    def test_withdrawing_one_link_preserves_asset_and_other_link(self):
        first = self.create_link().json()["evidence_link"]
        second = self.create_link(target_type="CorrectiveAction").json()["evidence_link"]
        response = self.client.post(
            f"/api/evidence-links/{first['evidence_link_id']}/withdraw/",
            {"reason": "Incorrect target revision selected."},
        )
        self.assertEqual(response.status_code, 200)
        withdrawn = response.json()["evidence_link"]
        self.assertEqual(withdrawn["status"], "withdrawn")
        self.assertEqual(withdrawn["withdrawn_by_id"], self.user.pk)
        self.assertEqual(withdrawn["withdrawal_reason"], "Incorrect target revision selected.")
        self.assertTrue(withdrawn["withdrawn_at"])
        withdrawal_event = EvidenceLinkWithdrawal.objects.get(evidence_link_id=first["evidence_link_id"])
        self.assertEqual(withdrawal_event.withdrawn_by_id, self.user.pk)
        self.assertEqual(withdrawal_event.actor_id, self.user.pk)
        self.assertEqual(withdrawal_event.actor_kind, "individual")
        self.assertEqual(withdrawal_event.actor_display_name, "link-owner")
        self.assertEqual(withdrawal_event.project_id, self.project_id)
        self.assertEqual(withdrawal_event.source_reference, f"EvidenceLink:{first['evidence_link_id']}")
        self.assertEqual(withdrawal_event.reason, "Incorrect target revision selected.")
        self.assertIsNotNone(withdrawal_event.occurred_at)
        self.assertIsNotNone(withdrawal_event.recorded_at)

        self.assertTrue(EvidenceAsset.objects.filter(pk=self.asset_id).exists())
        self.assertEqual(EvidenceLink.objects.count(), 2)
        self.assertTrue(EvidenceLink.objects.get(pk=second["evidence_link_id"]).is_withdrawn is False)
        self.assertTrue(EvidenceLink.objects.get(pk=first["evidence_link_id"]).is_withdrawn)

        listing = self.client.get(f"/api/evidence/{self.asset_id}/links/")
        self.assertEqual(listing.status_code, 200)
        statuses = {item["evidence_link_id"]: item["status"]
                    for item in listing.json()["evidence_links"]}
        self.assertEqual(statuses[first["evidence_link_id"]], "withdrawn")
        self.assertEqual(statuses[second["evidence_link_id"]], "active")

        download = self.client.get(f"/api/evidence/{self.asset_id}/download/")
        self.assertEqual(download.status_code, 200)
        self.assertEqual(b"".join(download.streaming_content), b"original evidence bytes")

    def test_withdrawal_event_rejects_a_project_scope_mismatch(self):
        from apps.evidence.models import EvidenceLinkWithdrawal

        link = self.create_link().json()["evidence_link"]
        evidence_link = EvidenceLink.objects.get(pk=link["evidence_link_id"])
        event = EvidenceLinkWithdrawal(
            evidence_link=evidence_link,
            project_id=uuid.uuid4(),
            actor=self.user,
            actor_kind="individual",
            actor_display_name="link-owner",
            reason="Invalid cross-project event.",
            occurred_at=timezone.now(),
            time_quality="exact",
        )
        with self.assertRaises(ValidationError):
            event.save()

    def test_withdrawal_event_requires_actor_snapshot(self):
        from apps.evidence.models import EvidenceLinkWithdrawal

        link = self.create_link().json()["evidence_link"]
        evidence_link = EvidenceLink.objects.get(pk=link["evidence_link_id"])
        event = EvidenceLinkWithdrawal(
            evidence_link=evidence_link,
            project_id=self.project_id,
            actor=self.user,
            actor_kind="individual",
            actor_display_name="",
            reason="Missing actor snapshot.",
            occurred_at=timezone.now(),
            time_quality="exact",
        )
        with self.assertRaises(ValidationError):
            event.save()

    def test_withdrawal_requires_a_reason(self):
        link = self.create_link().json()["evidence_link"]
        response = self.client.post(
            f"/api/evidence-links/{link['evidence_link_id']}/withdraw/", {"reason": " "}
        )
        self.assertEqual(response.status_code, 400)
        self.assertFalse(EvidenceLink.objects.get(pk=link["evidence_link_id"]).is_withdrawn)

    def test_second_withdrawal_is_refused_without_overwriting_first_event(self):
        link = self.create_link().json()["evidence_link"]
        url = f"/api/evidence-links/{link['evidence_link_id']}/withdraw/"
        first = self.client.post(url, {"reason": "Duplicate link."})
        self.assertEqual(first.status_code, 200)
        original = first.json()["evidence_link"]
        second = self.client.post(url, {"reason": "Attempt to rewrite history."})
        self.assertEqual(second.status_code, 409)
        current = EvidenceLink.objects.get(pk=link["evidence_link_id"])
        self.assertEqual(current.withdrawal_reason, original["withdrawal_reason"])
        self.assertEqual(current.withdrawn_at.isoformat(), original["withdrawn_at"])

    def test_link_target_and_asset_cannot_be_edited_or_deleted(self):
        link = EvidenceLink.objects.create(
            evidence_asset=self.asset,
            target_type="Inspection",
            target_record_id=uuid.uuid4(),
            target_revision_id=uuid.uuid4(),
            purpose=EvidenceLink.PURPOSE_SUPPORTS,
            created_by=self.user,
        )
        link.target_type = "Observation"
        with self.assertRaises(ValidationError):
            link.save()
        with self.assertRaises(ValidationError):
            link.delete()

    def test_invalid_purpose_and_missing_target_identifiers_are_rejected(self):
        bad_purpose = self.client.post(
            f"/api/evidence/{self.asset_id}/links/create/",
            {
                "target_type": "Inspection",
                "target_record_id": str(uuid.uuid4()),
                "target_revision_id": str(uuid.uuid4()),
                "purpose": "maybe",
            },
        )
        self.assertEqual(bad_purpose.status_code, 400)
        missing_target = self.client.post(
            f"/api/evidence/{self.asset_id}/links/create/",
            {"target_type": "Inspection", "purpose": "supports"},
        )
        self.assertEqual(missing_target.status_code, 400)
        self.assertEqual(EvidenceLink.objects.count(), 0)


class EvidenceLinkLegacyWithdrawalTests(EvidenceLinkApiTests):
    def test_legacy_withdrawal_fields_do_not_fabricate_a_domain_record_time(self):
        link_response = self.create_link()
        link_id = link_response.json()["evidence_link"]["evidence_link_id"]
        # Simulate a pre-migration row: legacy convenience fields exist, no event row.
        EvidenceLink.objects.filter(pk=link_id).update(
            withdrawn_at=timezone.now(),
            withdrawn_by=self.user,
            withdrawal_reason="Legacy withdrawal before event migration.",
        )
        self.assertFalse(EvidenceLinkWithdrawal.objects.filter(evidence_link_id=link_id).exists())
        self.assertIsNotNone(EvidenceLink.objects.get(pk=link_id).withdrawn_at)
