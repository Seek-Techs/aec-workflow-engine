import json
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.utils import timezone

from apps.decisions.models import DecisionBasisItem, DecisionBasisSnapshot, ReviewDecision
from apps.evidence.models import EvidenceAsset, EvidenceLink, EvidenceSupersession


class DecisionBasisSnapshotTests(TestCase):
    def setUp(self):
        self.media_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.media_dir.cleanup)
        override = override_settings(MEDIA_ROOT=self.media_dir.name)
        override.enable()
        self.addCleanup(override.disable)
        self.user = get_user_model().objects.create_user(username="decision-maker", password="test-password")
        self.client.force_login(self.user)
        self.project_id = uuid.uuid4()
        self.asset_id = self.register_asset(b"decision evidence A")
        self.link_id = self.create_link(self.asset_id)

    def register_asset(self, content):
        response = self.client.post("/api/evidence/", {
            "project_id": str(self.project_id),
            "file": SimpleUploadedFile("inspection.pdf", content, content_type="application/pdf"),
        })
        self.assertEqual(response.status_code, 201)
        return response.json()["evidence"]["evidence_asset_id"]

    def create_link(self, asset_id, *, target_type="InspectionItem"):
        response = self.client.post(f"/api/evidence/{asset_id}/links/create/", {
            "target_type": target_type,
            "target_record_id": str(uuid.uuid4()),
            "target_revision_id": str(uuid.uuid4()),
            "purpose": "supports",
        })
        self.assertEqual(response.status_code, 201)
        return response.json()["evidence_link"]["evidence_link_id"]

    def decision_payload(self, items=None):
        return {
            "project_id": str(self.project_id),
            "target_type": "CorrectiveAction",
            "target_record_id": str(uuid.uuid4()),
            "target_revision_id": str(uuid.uuid4()),
            "decision_kind": "review",
            "outcome": "conditional",
            "conditions": "Complete the outstanding edge protection.",
            "comments": "Evidence reviewed for this exact corrective-action revision.",
            "items": items if items is not None else [{
                "evidence_asset_id": self.asset_id,
                "evidence_link_id": self.link_id,
                "disposition": "relied_upon",
            }],
        }

    def record(self, payload=None):
        return self.client.post(
            "/api/decisions/", data=json.dumps(payload or self.decision_payload()),
            content_type="application/json",
        )

    def test_decision_and_exact_asset_link_basis_are_recorded(self):
        response = self.record()
        self.assertEqual(response.status_code, 201)
        data = response.json()
        decision = data["decision"]
        basis = data["basis_snapshot"]
        self.assertEqual(decision["decided_by_id"], self.user.pk)
        self.assertEqual(decision["authority_verification_status"], "not_implemented")
        self.assertEqual(basis["decision_snapshot"]["target_revision_id"], decision["target_revision_id"])
        self.assertEqual(len(basis["items"]), 1)
        item = basis["items"][0]
        self.assertEqual(item["evidence_asset_id"], self.asset_id)
        self.assertEqual(item["evidence_link_id"], self.link_id)
        self.assertEqual(item["captured_state"]["content_hash"], EvidenceAsset.objects.get(pk=self.asset_id).content_hash)
        self.assertEqual(item["captured_state"]["link_status_at_capture"], "active")
        self.assertEqual(item["captured_state"]["integrity_at_capture"]["status"], "verified")
        self.assertTrue(basis["integrity"]["matches"])

    def test_later_link_withdrawal_and_asset_replacement_do_not_change_snapshot(self):
        response = self.record()
        self.assertEqual(response.status_code, 201)
        decision_id = response.json()["decision"]["decision_id"]
        original = EvidenceAsset.objects.get(pk=self.asset_id)
        original_hash = original.content_hash
        original_link = EvidenceLink.objects.get(pk=self.link_id)

        withdrawal = self.client.post(
            f"/api/evidence-links/{self.link_id}/withdraw/", {"reason": "Superseded inspection link."}
        )
        self.assertEqual(withdrawal.status_code, 200)
        replacement = self.client.post(
            f"/api/evidence/{self.asset_id}/replace/",
            {"file": SimpleUploadedFile("replacement.pdf", b"replacement evidence"),
             "reason": "Corrected inspection report."},
        )
        self.assertEqual(replacement.status_code, 201)
        new_link = self.create_link(replacement.json()["replacement_evidence"]["evidence_asset_id"],
                                    target_type="CorrectiveAction")

        reconstructed = self.client.get(f"/api/decisions/{decision_id}/")
        self.assertEqual(reconstructed.status_code, 200)
        basis = reconstructed.json()["basis_snapshot"]
        item = basis["items"][0]
        self.assertEqual(item["evidence_asset_id"], self.asset_id)
        self.assertEqual(item["evidence_link_id"], self.link_id)
        self.assertEqual(item["captured_state"]["content_hash"], original_hash)
        self.assertEqual(item["captured_state"]["link_status_at_capture"], "active")
        self.assertIsNone(item["captured_state"]["evidence_link"]["withdrawn_at"])
        self.assertEqual(item["captured_state"]["lifecycle_status_at_capture"], "registered")
        self.assertEqual(basis["integrity"]["status"], "verified")
        self.assertNotEqual(new_link, self.link_id)
        original_link.refresh_from_db()
        self.assertTrue(original_link.is_withdrawn)
        self.assertEqual(EvidenceSupersession.objects.count(), 1)

    def test_snapshot_captures_withdrawn_link_and_excluded_item_reason(self):
        withdrawn = self.client.post(
            f"/api/evidence-links/{self.link_id}/withdraw/", {"reason": "Wrong target selected."}
        )
        self.assertEqual(withdrawn.status_code, 200)
        response = self.record(self.decision_payload(items=[{
            "evidence_asset_id": self.asset_id,
            "evidence_link_id": self.link_id,
            "disposition": "considered_not_relied_upon",
            "disposition_reason": "Link was withdrawn before the review.",
        }]))
        self.assertEqual(response.status_code, 201)
        item = response.json()["basis_snapshot"]["items"][0]
        self.assertEqual(item["disposition"], "considered_not_relied_upon")
        self.assertEqual(item["captured_state"]["link_status_at_capture"], "withdrawn")
        self.assertEqual(item["captured_state"]["evidence_link"]["withdrawal_reason"], "Wrong target selected.")

    def test_unlinked_asset_can_be_included_and_not_relied_upon_requires_reason(self):
        second_id = self.register_asset(b"context-only evidence")
        invalid = self.record(self.decision_payload(items=[{
            "evidence_asset_id": second_id, "disposition": "considered_not_relied_upon",
        }]))
        self.assertEqual(invalid.status_code, 400)
        valid = self.record(self.decision_payload(items=[{
            "evidence_asset_id": second_id, "disposition": "considered_not_relied_upon",
            "disposition_reason": "Outside the examined work area.",
        }]))
        self.assertEqual(valid.status_code, 201)
        item = valid.json()["basis_snapshot"]["items"][0]
        self.assertIsNone(item["evidence_link_id"])
        self.assertEqual(item["captured_state"]["link_status_at_capture"], "not_linked")

    def test_cross_project_asset_and_mismatched_link_are_refused(self):
        other_project = uuid.uuid4()
        response = self.client.post("/api/evidence/", {
            "project_id": str(other_project),
            "file": SimpleUploadedFile("other.pdf", b"other project"),
        })
        other_asset_id = response.json()["evidence"]["evidence_asset_id"]
        cross_project = self.record(self.decision_payload(items=[{
            "evidence_asset_id": other_asset_id, "disposition": "relied_upon",
        }]))
        self.assertEqual(cross_project.status_code, 400)
        second_asset_id = self.register_asset(b"second same project")
        mismatch = self.record(self.decision_payload(items=[{
            "evidence_asset_id": second_asset_id, "evidence_link_id": self.link_id,
            "disposition": "relied_upon",
        }]))
        self.assertEqual(mismatch.status_code, 400)

    def test_duplicate_asset_link_pair_and_empty_basis_are_refused(self):
        duplicate = self.record(self.decision_payload(items=[
            {"evidence_asset_id": self.asset_id, "evidence_link_id": self.link_id, "disposition": "relied_upon"},
            {"evidence_asset_id": self.asset_id, "evidence_link_id": self.link_id, "disposition": "relied_upon"},
        ]))
        self.assertEqual(duplicate.status_code, 400)
        empty = self.record(self.decision_payload(items=[]))
        self.assertEqual(empty.status_code, 400)
        self.assertEqual(ReviewDecision.objects.count(), 0)

    def test_decision_snapshot_and_items_cannot_be_edited_or_deleted(self):
        response = self.record()
        decision = ReviewDecision.objects.get(pk=response.json()["decision"]["decision_id"])
        snapshot = DecisionBasisSnapshot.objects.get(pk=response.json()["basis_snapshot"]["snapshot_id"])
        item = DecisionBasisItem.objects.get(snapshot=snapshot)
        decision.comments = "Changed after the decision."
        with self.assertRaises(ValidationError):
            decision.save()
        with self.assertRaises(ValidationError):
            decision.delete()
        snapshot.snapshot_hash = "0" * 64
        with self.assertRaises(ValidationError):
            snapshot.save()
        with self.assertRaises(ValidationError):
            snapshot.delete()
        item.disposition = "considered_not_relied_upon"
        with self.assertRaises(ValidationError):
            item.save()
        with self.assertRaises(ValidationError):
            item.delete()

    def test_malformed_basis_item_is_refused_without_creating_a_decision(self):
        response = self.record(self.decision_payload(items=["not-an-object"]))
        self.assertEqual(response.status_code, 400)
        self.assertEqual(ReviewDecision.objects.count(), 0)

    def test_snapshot_hash_detects_direct_database_content_change(self):
        response = self.record()
        snapshot = DecisionBasisSnapshot.objects.get(pk=response.json()["basis_snapshot"]["snapshot_id"])
        item = snapshot.items.first()
        DecisionBasisItem.objects.filter(pk=item.pk).update(
            disposition_reason="Changed outside the model save guard."
        )
        reconstructed = self.client.get(f"/api/decisions/{snapshot.decision_id}/")
        self.assertEqual(reconstructed.status_code, 200)
        self.assertEqual(reconstructed.json()["basis_snapshot"]["integrity"]["status"], "mismatch")


    def test_independent_reconstruction_export_survives_current_evidence_mutation(self):
        response = self.record()
        self.assertEqual(response.status_code, 201)
        decision_id = response.json()["decision"]["decision_id"]

        first_export = self.client.get(f"/api/decisions/{decision_id}/reconstruction/")
        self.assertEqual(first_export.status_code, 200)
        self.assertIn("attachment;", first_export["Content-Disposition"])
        original_package = first_export.json()
        self.assertEqual(original_package["snapshot_integrity"]["status"], "verified")

        # Deliberately bypass model save guards to mutate live evidence records.
        EvidenceAsset.objects.filter(pk=self.asset_id).update(
            file_name="changed-current-file-name.pdf", content_hash="0" * 64
        )
        EvidenceLink.objects.filter(pk=self.link_id).update(
            target_type="ChangedCurrentTarget",
            target_revision_id=uuid.uuid4(),
            purpose="contradicts",
            withdrawn_at=timezone.now(),
            withdrawn_by=self.user,
            withdrawal_reason="Changed after the decision.",
        )

        second_export = self.client.get(f"/api/decisions/{decision_id}/reconstruction/")
        self.assertEqual(second_export.status_code, 200)
        reconstructed_package = second_export.json()
        self.assertEqual(reconstructed_package["decision"], original_package["decision"])
        self.assertEqual(reconstructed_package["basis"], original_package["basis"])
        self.assertEqual(reconstructed_package["snapshot_integrity"]["status"], "verified")
        captured = reconstructed_package["basis"]["items"][0]["captured_state"]
        self.assertEqual(captured["file_name"], "inspection.pdf")
        self.assertEqual(captured["link_status_at_capture"], "active")
        self.assertEqual(captured["evidence_link"]["target_type"], "InspectionItem")
        self.assertEqual(captured["evidence_link"]["purpose"], "supports")

        verifier = Path(__file__).resolve().parents[1] / "scripts" / "verify_decision_reconstruction.py"
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", suffix=".json") as package_file:
            json.dump(reconstructed_package, package_file)
            package_file.flush()
            verified = subprocess.run(
                [sys.executable, str(verifier), package_file.name],
                capture_output=True, text=True, check=False,
            )
        self.assertEqual(verified.returncode, 0, verified.stdout + verified.stderr)
        self.assertIn("RECONSTRUCTION PACKAGE: VERIFIED", verified.stdout)
        self.assertIn("no live application records were queried", verified.stdout)
        self.assertIn("inspection.pdf", verified.stdout)
        self.assertIn("Complete the outstanding edge protection.", verified.stdout)
        self.assertIn("InspectionItem", verified.stdout)

    def test_offline_verifier_rejects_tampered_reconstruction_package(self):
        response = self.record()
        decision_id = response.json()["decision"]["decision_id"]
        package = self.client.get(f"/api/decisions/{decision_id}/reconstruction/").json()
        package["basis"]["items"][0]["captured_state"]["file_name"] = "tampered-after-export.pdf"

        verifier = Path(__file__).resolve().parents[1] / "scripts" / "verify_decision_reconstruction.py"
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", suffix=".json") as package_file:
            json.dump(package, package_file)
            package_file.flush()
            result = subprocess.run(
                [sys.executable, str(verifier), package_file.name],
                capture_output=True, text=True, check=False,
            )
        self.assertEqual(result.returncode, 1)
        self.assertIn("RECONSTRUCTION PACKAGE: INVALID", result.stdout)
        self.assertIn("Package SHA-256 does not match", result.stdout)

    def test_reconstruction_export_obeys_decision_access_control(self):
        response = self.record()
        decision_id = response.json()["decision"]["decision_id"]
        other = get_user_model().objects.create_user(username="other-export-user", password="test-password")
        self.client.force_login(other)
        self.assertEqual(self.client.get(f"/api/decisions/{decision_id}/reconstruction/").status_code, 404)
        self.client.logout()
        self.assertEqual(self.client.get(f"/api/decisions/{decision_id}/reconstruction/").status_code, 401)

    def test_other_user_cannot_retrieve_decision_and_unauthenticated_is_refused(self):
        response = self.record()
        decision_id = response.json()["decision"]["decision_id"]
        other = get_user_model().objects.create_user(username="other-decision-user", password="test-password")
        self.client.force_login(other)
        self.assertEqual(self.client.get(f"/api/decisions/{decision_id}/").status_code, 404)
        self.client.logout()
        self.assertEqual(self.client.post("/api/decisions/", data="{}", content_type="application/json").status_code, 401)
