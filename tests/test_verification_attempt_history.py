import hashlib
import tempfile
import uuid
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.utils import timezone

from apps.evidence.models import EvidenceAsset, EvidenceLink, EvidenceLinkWithdrawal, EvidenceSupersession
from apps.history.models import (
    CorrectiveAction, CorrectiveActionRevision, Observation, VerificationAttempt,
)
from apps.history.verification import VerificationAttemptEvidence


class VerificationAttemptHistoryTests(TestCase):
    def setUp(self):
        self.media_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.media_dir.cleanup)
        self.settings_override = override_settings(MEDIA_ROOT=self.media_dir.name)
        self.settings_override.enable()
        self.addCleanup(self.settings_override.disable)
        self.user = get_user_model().objects.create_user(username="verification-engineer")
        self.project_id = uuid.uuid4()
        self.other_project_id = uuid.uuid4()
        self.now = timezone.now()
        self.observation = Observation.objects.create(
            project_id=self.project_id, observation_code="OBS-DRAIN-001", created_by=self.user,
        )
        self.action = CorrectiveAction.objects.create(
            project_id=self.project_id, observation=self.observation,
            action_code="CA-DRAIN-001", created_by=self.user,
        )
        self.revision = CorrectiveActionRevision(
            action=self.action, project_id=self.project_id, revision_label="Rev 01",
            description="Rectify the defective drainage channel and request reinspection.",
            actor=self.user, actor_kind="individual", actor_display_name="Site Engineer",
            occurred_at=self.now, time_quality="exact",
            source_reference="Illustrative corrective action register",
        )
        self.revision.save()
        self.asset = self.make_asset(self.project_id, b"inspection evidence bytes")
        self.link = self.make_link(self.asset)

    def make_asset(self, project_id, content):
        return EvidenceAsset.objects.create(
            project_id=project_id,
            file=SimpleUploadedFile("inspection-photo.jpg", content, content_type="image/jpeg"),
            file_name="inspection-photo.jpg",
            media_type="image/jpeg",
            file_size=len(content),
            content_hash=hashlib.sha256(content).hexdigest(),
            uploaded_by=self.user,
        )

    def make_link(self, asset, *, target_record_id=None):
        return EvidenceLink.objects.create(
            evidence_asset=asset, target_type="CorrectiveAction",
            target_record_id=target_record_id or self.action.pk,
            target_revision_id=self.revision.pk,
            purpose=EvidenceLink.PURPOSE_SUPPORTS, created_by=self.user,
        )

    def attribution(self, **overrides):
        values = {
            "project_id": self.project_id, "action": self.action, "actor": self.user,
            "actor_kind": "individual", "actor_display_name": "Consultant Engineer",
            "occurred_at": self.now, "time_quality": "exact",
            "source_reference": "Illustrative drainage verification record",
        }
        values.update(overrides)
        return values

    def make_attempt(self, number, outcome, **overrides):
        values = {
            **self.attribution(), "attempt_number": number, "outcome": outcome,
            "action_revision": self.revision,
            "findings": "Inspection findings recorded." if outcome == "verified" else "",
            "reason": "" if outcome == "verified" else "Specified corrective work was not fully demonstrated.",
            "evidence_basis": [{
                "evidence_link_id": str(self.link.pk),
                "asset_id": str(self.asset.pk),
                "disposition": "considered",
            }],
        }
        values.update(overrides)
        attempt = VerificationAttempt(**values)
        attempt.save()
        return attempt

    def test_failed_and_successful_attempts_remain_distinct(self):
        first = self.make_attempt(1, VerificationAttempt.OUTCOME_NOT_VERIFIED)
        second = self.make_attempt(
            2, VerificationAttempt.OUTCOME_VERIFIED,
            occurred_at=self.now + timedelta(days=4),
            findings="Follow-up inspection confirmed the specified corrective work.", reason="",
        )
        history = list(self.action.verification_attempts.order_by("attempt_number"))
        self.assertEqual([item.event_id for item in history], [first.event_id, second.event_id])
        self.assertEqual(first.outcome, VerificationAttempt.OUTCOME_NOT_VERIFIED)
        self.assertEqual(second.outcome, VerificationAttempt.OUTCOME_VERIFIED)
        self.assertEqual(first.reason, "Specified corrective work was not fully demonstrated.")
        self.assertEqual(first.evidence_items.count(), 1)

    def test_attempt_is_immutable_and_cannot_be_deleted(self):
        attempt = self.make_attempt(1, VerificationAttempt.OUTCOME_NOT_VERIFIED)
        attempt.outcome = VerificationAttempt.OUTCOME_VERIFIED
        with self.assertRaises(ValidationError):
            attempt.save()
        with self.assertRaises(ValidationError):
            attempt.delete()

    def test_attempt_rejects_cross_project_action_or_revision(self):
        with self.assertRaises(ValidationError):
            self.make_attempt(1, VerificationAttempt.OUTCOME_NOT_VERIFIED, project_id=self.other_project_id)
        other_observation = Observation.objects.create(
            project_id=self.project_id, observation_code="OBS-OTHER", created_by=self.user
        )
        other_action = CorrectiveAction.objects.create(
            project_id=self.project_id, observation=other_observation,
            action_code="CA-OTHER", created_by=self.user
        )
        invalid = VerificationAttempt(
            **self.attribution(action=other_action), attempt_number=1,
            outcome=VerificationAttempt.OUTCOME_VERIFIED, action_revision=self.revision,
            findings="Invalid cross-action revision.",
        )
        with self.assertRaises(ValidationError):
            invalid.save()

    def test_attempt_number_must_be_unique_per_action(self):
        self.make_attempt(1, VerificationAttempt.OUTCOME_NOT_VERIFIED)
        with self.assertRaises(ValidationError):
            self.make_attempt(1, VerificationAttempt.OUTCOME_NOT_VERIFIED)

    def test_unsuccessful_attempt_requires_reason_and_verified_requires_findings(self):
        with self.assertRaises(ValidationError):
            self.make_attempt(1, VerificationAttempt.OUTCOME_NOT_VERIFIED, reason="")
        with self.assertRaises(ValidationError):
            self.make_attempt(2, VerificationAttempt.OUTCOME_VERIFIED, findings="")

    def test_unknown_occurrence_time_is_explicit_and_record_time_is_retained(self):
        attempt = self.make_attempt(
            1, VerificationAttempt.OUTCOME_NOT_VERIFIED, occurred_at=None,
            time_quality="unknown", actor_kind="imported", actor=None,
            actor_display_name="Imported verification register",
        )
        self.assertIsNone(attempt.occurred_at)
        self.assertIsNotNone(attempt.recorded_at)

    def test_evidence_basis_requires_existing_registered_link_and_asset(self):
        invalid = VerificationAttempt(
            **self.attribution(), attempt_number=1,
            outcome=VerificationAttempt.OUTCOME_NOT_VERIFIED,
            reason="Evidence reference does not exist.",
            evidence_basis=[{
                "evidence_link_id": str(uuid.uuid4()),
                "asset_id": str(uuid.uuid4()), "disposition": "considered",
            }],
        )
        with self.assertRaises(ValidationError):
            invalid.save()

    def test_evidence_basis_rejects_cross_project_link(self):
        other_asset = self.make_asset(self.other_project_id, b"other project evidence")
        other_link = self.make_link(other_asset)
        invalid = VerificationAttempt(
            **self.attribution(), attempt_number=1,
            outcome=VerificationAttempt.OUTCOME_NOT_VERIFIED,
            reason="Cross-project evidence is not permitted.",
            evidence_basis=[{
                "evidence_link_id": str(other_link.pk),
                "asset_id": str(other_asset.pk), "disposition": "considered",
            }],
        )
        with self.assertRaises(ValidationError):
            invalid.save()

    def test_evidence_basis_rejects_asset_that_does_not_match_link(self):
        other_asset = self.make_asset(self.project_id, b"different asset")
        invalid = VerificationAttempt(
            **self.attribution(), attempt_number=1,
            outcome=VerificationAttempt.OUTCOME_NOT_VERIFIED,
            reason="Evidence link and asset mismatch.",
            evidence_basis=[{
                "evidence_link_id": str(self.link.pk),
                "asset_id": str(other_asset.pk), "disposition": "considered",
            }],
        )
        with self.assertRaises(ValidationError):
            invalid.save()

    def test_pre_existing_link_withdrawal_event_is_captured(self):
        self.link.withdrawn_at = self.now
        self.link.withdrawn_by = self.user
        self.link.withdrawal_reason = "Withdrawn before verification."
        self.link.save()
        event = EvidenceLinkWithdrawal.objects.create(
            evidence_link=self.link,
            project_id=self.project_id,
            actor=self.user,
            actor_kind="individual",
            actor_display_name="verification-engineer",
            reason="Withdrawn before verification.",
            occurred_at=self.now,
            time_quality="exact",
            source_reference=f"EvidenceLink:{self.link.pk}",
        )
        attempt = self.make_attempt(1, VerificationAttempt.OUTCOME_NOT_VERIFIED)
        item = attempt.evidence_items.get()
        self.assertEqual(item.link_withdrawal_event_id_snapshot, event.event_id)
        self.assertEqual(item.link_withdrawal_event_occurred_at_snapshot, event.occurred_at)
        self.assertEqual(item.link_withdrawal_event_recorded_at_snapshot, event.recorded_at)
        self.assertEqual(item.link_withdrawal_event_actor_snapshot, event.actor_display_name)
        self.assertEqual(item.link_withdrawn_at_snapshot, self.link.withdrawn_at)

    def test_post_verification_link_withdrawal_does_not_change_captured_state(self):
        attempt = self.make_attempt(1, VerificationAttempt.OUTCOME_NOT_VERIFIED)
        item = attempt.evidence_items.get()
        self.assertIsNone(item.link_withdrawn_at_snapshot)
        self.link.withdrawn_at = timezone.now()
        self.link.withdrawn_by = self.user
        self.link.withdrawal_reason = "Link withdrawn after verification."
        self.link.save()
        item.refresh_from_db()
        self.assertIsNone(item.link_withdrawn_at_snapshot)
        self.assertIsNotNone(self.link.__class__.objects.get(pk=self.link.pk).withdrawn_at)

    def test_post_verification_asset_supersession_does_not_change_captured_state(self):
        attempt = self.make_attempt(1, VerificationAttempt.OUTCOME_NOT_VERIFIED)
        item = attempt.evidence_items.get()
        self.assertIsNone(item.supersession_event_id_snapshot)
        replacement = self.make_asset(self.project_id, b"replacement evidence bytes")
        event = EvidenceSupersession.objects.create(
            original_asset=self.asset, replacement_asset=replacement,
            superseded_by=self.user, reason="Replacement issued after verification.",
            occurred_at=timezone.now(),
        )
        item.refresh_from_db()
        self.assertIsNone(item.supersession_event_id_snapshot)
        self.assertNotEqual(item.supersession_event_id_snapshot, event.pk)

    def test_evidence_snapshot_captures_hash_and_exact_link_asset_identity(self):
        attempt = self.make_attempt(1, VerificationAttempt.OUTCOME_NOT_VERIFIED)
        item = attempt.evidence_items.get()
        self.assertEqual(item.evidence_link_id, self.link.pk)
        self.assertEqual(item.evidence_asset_id, self.asset.pk)
        self.assertEqual(item.asset_content_hash_snapshot, self.asset.content_hash)
        self.assertEqual(item.disposition, "considered")
        with self.assertRaises(ValidationError):
            item.delete()
