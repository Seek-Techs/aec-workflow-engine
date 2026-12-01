import uuid
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from apps.history.models import (
    CorrectiveAction,
    CorrectiveActionRevision,
    Observation,
    VerificationAttempt,
)


class VerificationAttemptHistoryTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="verification-engineer")
        self.project_id = uuid.uuid4()
        self.other_project_id = uuid.uuid4()
        self.now = timezone.now()
        self.observation = Observation.objects.create(
            project_id=self.project_id,
            observation_code="OBS-DRAIN-001",
            created_by=self.user,
        )
        self.action = CorrectiveAction.objects.create(
            project_id=self.project_id,
            observation=self.observation,
            action_code="CA-DRAIN-001",
            created_by=self.user,
        )
        self.revision = CorrectiveActionRevision(
            action=self.action,
            project_id=self.project_id,
            revision_label="Rev 01",
            description="Rectify the defective drainage channel and request reinspection.",
            actor=self.user,
            actor_kind="individual",
            actor_display_name="Site Engineer",
            occurred_at=self.now,
            time_quality="exact",
            source_reference="Illustrative corrective action register",
        )
        self.revision.save()

    def attribution(self, **overrides):
        values = {
            "project_id": self.project_id,
            "action": self.action,
            "actor": self.user,
            "actor_kind": "individual",
            "actor_display_name": "Consultant Engineer",
            "occurred_at": self.now,
            "time_quality": "exact",
            "source_reference": "Illustrative drainage verification record",
        }
        values.update(overrides)
        return values

    def make_attempt(self, number, outcome, **overrides):
        values = {
            **self.attribution(),
            "attempt_number": number,
            "outcome": outcome,
            "action_revision": self.revision,
            "findings": "Inspection findings recorded." if outcome == "verified" else "",
            "reason": "" if outcome == "verified" else "Specified corrective work was not fully demonstrated.",
            "evidence_basis": [
                {"evidence_link_id": str(uuid.uuid4()), "asset_id": str(uuid.uuid4()), "disposition": "considered"}
            ],
        }
        values.update(overrides)
        attempt = VerificationAttempt(**values)
        attempt.save()
        return attempt

    def test_failed_and_successful_attempts_remain_distinct(self):
        first = self.make_attempt(1, VerificationAttempt.OUTCOME_NOT_VERIFIED)
        second = self.make_attempt(
            2,
            VerificationAttempt.OUTCOME_VERIFIED,
            occurred_at=self.now + timedelta(days=4),
            findings="Follow-up inspection confirmed the specified corrective work.",
            reason="",
        )
        history = list(self.action.verification_attempts.order_by("attempt_number"))
        self.assertEqual([item.event_id for item in history], [first.event_id, second.event_id])
        self.assertEqual(first.outcome, VerificationAttempt.OUTCOME_NOT_VERIFIED)
        self.assertEqual(second.outcome, VerificationAttempt.OUTCOME_VERIFIED)
        self.assertEqual(first.reason, "Specified corrective work was not fully demonstrated.")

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
            **self.attribution(action=other_action),
            attempt_number=1,
            outcome=VerificationAttempt.OUTCOME_VERIFIED,
            action_revision=self.revision,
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
            1,
            VerificationAttempt.OUTCOME_NOT_VERIFIED,
            occurred_at=None,
            time_quality="unknown",
            actor_kind="imported",
            actor=None,
            actor_display_name="Imported verification register",
        )
        self.assertIsNone(attempt.occurred_at)
        self.assertIsNotNone(attempt.recorded_at)

    def test_evidence_basis_is_a_frozen_structured_snapshot(self):
        attempt = self.make_attempt(1, VerificationAttempt.OUTCOME_NOT_VERIFIED)
        self.assertEqual(attempt.evidence_basis[0]["disposition"], "considered")
        with self.assertRaises(ValidationError):
            self.make_attempt(
                2,
                VerificationAttempt.OUTCOME_NOT_VERIFIED,
                evidence_basis=[{"asset_id": str(uuid.uuid4())}],
            )

    def test_corrective_action_revision_must_belong_to_the_same_action(self):
        other_observation = Observation.objects.create(
            project_id=self.project_id, observation_code="OBS-SECOND", created_by=self.user
        )
        other_action = CorrectiveAction.objects.create(
            project_id=self.project_id, observation=other_observation,
            action_code="CA-SECOND", created_by=self.user
        )
        other_revision = CorrectiveActionRevision(
            action=other_action,
            project_id=self.project_id,
            revision_label="Rev 01",
            description="Other action revision.",
            actor=self.user,
            actor_kind="individual",
            actor_display_name="Site Engineer",
            occurred_at=self.now,
            time_quality="exact",
            source_reference="Other action record",
        )
        other_revision.save()
        with self.assertRaises(ValidationError):
            self.make_attempt(
                1,
                VerificationAttempt.OUTCOME_NOT_VERIFIED,
                action_revision=other_revision,
            )
