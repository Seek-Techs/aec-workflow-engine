import uuid
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from apps.history.models import (
    CorrectiveAction, CorrectiveActionRevision, CorrectiveActionStatusEvent,
    Observation, ObservationRevision, ObservationStatusEvent,
)


class ObservationAndCorrectiveActionHistoryTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="observation-reviewer")
        self.project_id = uuid.uuid4()
        self.now = timezone.now()
        self.observation = Observation.objects.create(
            project_id=self.project_id,
            observation_code="OBS-DRAIN-014",
            created_by=self.user,
        )

    def attribution(self, **overrides):
        values = {
            "project_id": self.project_id,
            "actor": self.user,
            "actor_kind": "individual",
            "actor_display_name": "Site Engineer",
            "occurred_at": self.now,
            "time_quality": "exact",
            "source_reference": "Illustrative inspection record OBS-DRAIN-014",
        }
        values.update(overrides)
        return values

    def make_observation_revision(self, observation=None, **overrides):
        values = {
            "observation": observation or self.observation,
            "revision_label": "Rev 01",
            "description": "Standing water and debris observed in the drainage channel.",
            "severity": "major",
            "location_reference": "E8, chainage 0+360",
            **self.attribution(),
        }
        values.update(overrides)
        revision = ObservationRevision(**values)
        revision.save()
        return revision

    def make_action(self, observation=None, **overrides):
        values = {
            "project_id": self.project_id,
            "observation": observation or self.observation,
            "action_code": "CA-DRAIN-014",
            "created_by": self.user,
        }
        values.update(overrides)
        return CorrectiveAction.objects.create(**values)

    def make_action_revision(self, action, **overrides):
        values = {
            "action": action,
            "revision_label": "Rev 01",
            "description": "Remove standing water and clear debris; present the channel for reinspection.",
            "responsible_party_name": "Drainage Contractor",
            "due_at": self.now + timedelta(days=2),
            **self.attribution(),
        }
        values.update(overrides)
        revision = CorrectiveActionRevision(**values)
        revision.save()
        return revision

    def test_observation_identity_and_content_revision_are_separate_and_immutable(self):
        revision = self.make_observation_revision()
        self.assertEqual(revision.observation_id, self.observation.observation_id)
        revision.description = "Silently changed description"
        with self.assertRaises(ValidationError):
            revision.save()
        with self.assertRaises(ValidationError):
            revision.delete()
        self.observation.observation_code = "CHANGED"
        with self.assertRaises(ValidationError):
            self.observation.save()

    def test_observation_revision_rejects_cross_project_parent_and_requirement_scope_is_checked_by_model(self):
        revision = ObservationRevision(
            observation=self.observation,
            revision_label="Bad",
            description="Cross-project revision",
            **self.attribution(project_id=uuid.uuid4()),
        )
        with self.assertRaises(ValidationError):
            revision.save()

    def test_observation_revision_cannot_supersede_another_observations_revision(self):
        first = self.make_observation_revision()
        other = Observation.objects.create(
            project_id=self.project_id, observation_code="OBS-OTHER", created_by=self.user
        )
        candidate = ObservationRevision(
            observation=other,
            revision_label="Rev 02",
            description="Unrelated observation revision",
            supersedes_revision_id=first.revision_id,
            correction_reason="Invalid cross-record supersession",
            **self.attribution(),
        )
        with self.assertRaises(ValidationError):
            candidate.save()

    def test_observation_status_history_is_append_only_and_keeps_both_timestamps(self):
        opened = ObservationStatusEvent(
            observation=self.observation,
            project_id=self.project_id,
            from_status="",
            to_status=ObservationStatusEvent.STATUS_OPEN,
            **self.attribution(),
        )
        opened.save()
        closed = ObservationStatusEvent(
            observation=self.observation,
            project_id=self.project_id,
            from_status=ObservationStatusEvent.STATUS_OPEN,
            to_status=ObservationStatusEvent.STATUS_CLOSED,
            reason="Corrective work inspected and accepted.",
            **self.attribution(occurred_at=self.now + timedelta(days=3)),
        )
        closed.save()
        self.assertLess(opened.recorded_at, closed.recorded_at)
        self.assertEqual(closed.to_status, ObservationStatusEvent.STATUS_CLOSED)
        closed.reason = "Rewritten closure"
        with self.assertRaises(ValidationError):
            closed.save()

    def test_observation_status_event_rejects_cross_project_and_invalid_transition(self):
        invalid_scope = ObservationStatusEvent(
            observation=self.observation,
            project_id=uuid.uuid4(),
            from_status="",
            to_status=ObservationStatusEvent.STATUS_OPEN,
            **self.attribution(),
        )
        with self.assertRaises(ValidationError):
            invalid_scope.save()

        invalid_transition = ObservationStatusEvent(
            observation=self.observation,
            project_id=self.project_id,
            from_status=ObservationStatusEvent.STATUS_OPEN,
            to_status=ObservationStatusEvent.STATUS_OPEN,
            **self.attribution(),
        )
        with self.assertRaises(ValidationError):
            invalid_transition.save()

    def test_corrective_action_must_belong_to_observation_project(self):
        with self.assertRaises(ValidationError):
            self.make_action(project_id=uuid.uuid4())

    def test_corrective_action_revision_is_immutable_and_parent_scoped(self):
        action = self.make_action()
        revision = self.make_action_revision(action)
        revision.description = "Silently changed action"
        with self.assertRaises(ValidationError):
            revision.save()
        with self.assertRaises(ValidationError):
            revision.delete()

        other_action = self.make_action(action_code="CA-OTHER")
        invalid = CorrectiveActionRevision(
            action=other_action,
            revision_label="Rev 02",
            description="Cross-action predecessor",
            supersedes_revision_id=revision.revision_id,
            correction_reason="Invalid predecessor",
            **self.attribution(),
        )
        with self.assertRaises(ValidationError):
            invalid.save()

    def test_corrective_action_status_events_preserve_failed_and_successful_attempt_states(self):
        action = self.make_action()
        revision = self.make_action_revision(action)
        submitted = CorrectiveActionStatusEvent(
            action=action,
            action_revision=revision,
            project_id=self.project_id,
            from_status=CorrectiveActionStatusEvent.STATUS_IN_PROGRESS,
            to_status=CorrectiveActionStatusEvent.STATUS_SUBMITTED,
            **self.attribution(),
        )
        submitted.save()
        not_verified = CorrectiveActionStatusEvent(
            action=action,
            action_revision=revision,
            project_id=self.project_id,
            from_status=CorrectiveActionStatusEvent.STATUS_SUBMITTED,
            to_status=CorrectiveActionStatusEvent.STATUS_NOT_VERIFIED,
            reason="The submitted work did not satisfy the inspection requirement.",
            **self.attribution(occurred_at=self.now + timedelta(days=1)),
        )
        not_verified.save()
        verified = CorrectiveActionStatusEvent(
            action=action,
            action_revision=revision,
            project_id=self.project_id,
            from_status=CorrectiveActionStatusEvent.STATUS_NOT_VERIFIED,
            to_status=CorrectiveActionStatusEvent.STATUS_VERIFIED,
            **self.attribution(occurred_at=self.now + timedelta(days=4)),
        )
        verified.save()
        events = list(action.status_events.order_by("occurred_at", "recorded_at", "event_id"))
        self.assertEqual(
            [event.to_status for event in events],
            [
                CorrectiveActionStatusEvent.STATUS_SUBMITTED,
                CorrectiveActionStatusEvent.STATUS_NOT_VERIFIED,
                CorrectiveActionStatusEvent.STATUS_VERIFIED,
            ],
        )
        self.assertLess(not_verified.occurred_at, verified.occurred_at)
        self.assertIsNotNone(not_verified.recorded_at)

    def test_corrective_action_status_event_rejects_revision_from_another_action(self):
        action = self.make_action()
        other_action = self.make_action(action_code="CA-OTHER")
        other_revision = self.make_action_revision(other_action)
        invalid = CorrectiveActionStatusEvent(
            action=action,
            action_revision=other_revision,
            project_id=self.project_id,
            from_status="",
            to_status=CorrectiveActionStatusEvent.STATUS_PROPOSED,
            **self.attribution(),
        )
        with self.assertRaises(ValidationError):
            invalid.save()
