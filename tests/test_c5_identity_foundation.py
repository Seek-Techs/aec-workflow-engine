import uuid
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from apps.history.identity import (
    IdentityBindingStatusEvent,
    IdentityPolicyReference,
    IndividualAccountBinding,
    IndividualIdentity,
)
from apps.history.identity_services import (
    IdentityBindingError,
    create_pending_account_binding,
    record_binding_status_transition,
)


class C5IdentityFoundationTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="identity-admin")
        self.verifier_user = get_user_model().objects.create_user(username="identity-verifier")
        self.project_id = uuid.uuid4()
        self.other_project_id = uuid.uuid4()
        self.now = timezone.now()
        self.person = self.make_identity("Person A")
        self.verifier = self.make_identity("Verifier A")

    def make_identity(self, label):
        return IndividualIdentity.objects.create(
            display_label=label,
            identity_source_reference="ILLUSTRATIVE: identity register reference",
            created_by=self.user,
        )

    def make_policy(self, project_id=None):
        return IdentityPolicyReference.objects.create(
            project_id=project_id or self.project_id,
            policy_code="IDENTITY-POLICY",
            revision_label="v1",
            policy_content={
                "authorised_verifiers": [{
                    "individual_id": str(self.verifier.individual_id),
                    "account_user_id": str(self.verifier_user.pk),
                }],
                "required_evidence_types": ["appointment_record", "account_control_record"],
            },
            source_reference="ILLUSTRATIVE: approved project identity policy, clause 4",
            created_by=self.user,
        )

    def make_binding(self, **overrides):
        values = {
            "project_id": self.project_id,
            "individual": self.person,
            "account_provider": "local-test",
            "account_subject": "immutable-subject-001",
            "account_user": self.verifier_user,
            "source_reference": "ILLUSTRATIVE: account identity register row 1",
            "established_by": self.user,
            "occurred_at": self.now,
            "effective_from": self.now,
            "actor_display_name": "Identity Administrator",
        }
        values.update(overrides)
        return create_pending_account_binding(**values)[0]

    def verify(self, binding, **overrides):
        values = {
            "binding": binding,
            "to_status": IdentityBindingStatusEvent.STATUS_VERIFIED,
            "actor_account": self.verifier_user,
            "actor_identity": self.verifier,
            "actor_display_name": "Verifier A",
            "reason": "ILLUSTRATIVE: evidence checked against the configured policy.",
            "occurred_at": self.now + timedelta(minutes=1),
            "evidence_references": [
                {"type": "appointment_record", "reference": "ILLUSTRATIVE: APPT-01", "provenance": "test fixture"},
                {"type": "account_control_record", "reference": "ILLUSTRATIVE: ACCOUNT-01", "provenance": "test fixture"},
            ],
        }
        if "identity_policy" not in overrides:
            if not hasattr(self, "_verification_policy"):
                self._verification_policy = self.make_policy()
            values["identity_policy"] = self._verification_policy
        values.update(overrides)
        return record_binding_status_transition(**values)

    def test_identity_is_stable_and_immutable(self):
        self.person.display_label = "Changed person label"
        with self.assertRaises(ValidationError):
            self.person.save()
        with self.assertRaises(ValidationError):
            self.person.delete()

    def test_account_binding_creation_starts_pending_atomically(self):
        binding = self.make_binding()
        self.assertEqual(binding.latest_recorded_status, IdentityBindingStatusEvent.STATUS_PENDING)
        self.assertEqual(binding.status_events.count(), 1)
        initial = binding.status_events.get()
        self.assertIsNone(initial.from_status)
        self.assertEqual(initial.to_status, IdentityBindingStatusEvent.STATUS_PENDING)
        self.assertEqual(initial.actor_account_id, self.user.pk)

    def test_account_subject_is_not_username_and_binding_is_immutable(self):
        binding = self.make_binding()
        self.verifier_user.username = "renamed-login"
        self.verifier_user.save()
        binding.refresh_from_db()
        self.assertEqual(binding.account_subject, "immutable-subject-001")
        binding.account_subject = "renamed-login"
        with self.assertRaises(ValidationError):
            binding.save()

    def test_binding_preserves_unknown_occurrence_time(self):
        binding = self.make_binding(occurred_at=None, time_quality=IndividualAccountBinding.TIME_UNKNOWN)
        self.assertIsNone(binding.occurred_at)
        self.assertIsNotNone(binding.recorded_at)
        initial = binding.status_events.get()
        self.assertIsNone(initial.occurred_at)
        self.assertIsNotNone(initial.recorded_at)

    def test_binding_rejects_overlapping_account_subject_intervals(self):
        self.make_binding()
        with self.assertRaises(ValidationError):
            self.make_binding(individual=self.verifier, effective_from=self.now + timedelta(days=1))

    def test_touching_binding_boundaries_are_not_assumed_non_overlapping(self):
        self.make_binding(effective_until=self.now + timedelta(days=1))
        with self.assertRaises(ValidationError):
            self.make_binding(effective_from=self.now + timedelta(days=1))

    def test_non_overlapping_rebinding_is_preserved_as_a_separate_record(self):
        first = self.make_binding(effective_until=self.now + timedelta(days=1))
        record_binding_status_transition(
            binding=first, to_status=IdentityBindingStatusEvent.STATUS_REVOKED,
            actor_account=self.user, actor_display_name="Identity Administrator",
            reason="ILLUSTRATIVE: prior account binding ended.",
            occurred_at=self.now + timedelta(days=1), effective_at=self.now + timedelta(days=1),
        )
        second = self.make_binding(
            individual=self.verifier,
            effective_from=self.now + timedelta(days=1, microseconds=1),
            effective_until=None,
        )
        self.assertNotEqual(first.binding_id, second.binding_id)
        self.assertEqual(first.latest_recorded_status, IdentityBindingStatusEvent.STATUS_REVOKED)
        self.assertEqual(second.latest_recorded_status, IdentityBindingStatusEvent.STATUS_PENDING)

    def test_verified_transition_requires_policy_evidence_and_authorised_verifier(self):
        binding = self.make_binding()
        with self.assertRaises(IdentityBindingError):
            self.verify(binding, identity_policy=None)
        with self.assertRaises(IdentityBindingError):
            self.verify(binding, evidence_references=[])
        with self.assertRaises(IdentityBindingError):
            self.verify(binding, evidence_references=[
                {"type": "appointment_record", "reference": "ILLUSTRATIVE: APPT-01"},
                {"type": "account_control_record", "reference": "ILLUSTRATIVE: ACCOUNT-01", "provenance": "test fixture"},
            ])
        with self.assertRaises(IdentityBindingError):
            self.verify(binding, actor_identity=self.person)
        with self.assertRaises(IdentityBindingError):
            self.verify(binding, actor_account=self.user)
        self.assertEqual(binding.latest_recorded_status, IdentityBindingStatusEvent.STATUS_PENDING)

    def test_verified_transition_succeeds_only_with_declared_policy_basis(self):
        binding = self.make_binding()
        event = self.verify(binding)
        self.assertEqual(event.from_status, IdentityBindingStatusEvent.STATUS_PENDING)
        self.assertEqual(event.to_status, IdentityBindingStatusEvent.STATUS_VERIFIED)
        self.assertEqual(binding.latest_recorded_status, IdentityBindingStatusEvent.STATUS_VERIFIED)
        self.assertEqual(event.identity_policy.project_id, self.project_id)

    def test_disputed_binding_remains_non_positive_until_explicit_resolution(self):
        binding = self.make_binding()
        record_binding_status_transition(
            binding=binding, to_status=IdentityBindingStatusEvent.STATUS_DISPUTED,
            actor_account=self.user, actor_display_name="Identity Administrator",
            reason="ILLUSTRATIVE: conflicting identity evidence received.",
            occurred_at=self.now + timedelta(minutes=1),
        )
        self.assertEqual(binding.latest_recorded_status, IdentityBindingStatusEvent.STATUS_DISPUTED)
        # A separate, attributable verification event is required to resolve the dispute.
        resolution = self.verify(binding)
        self.assertEqual(resolution.from_status, IdentityBindingStatusEvent.STATUS_DISPUTED)
        self.assertEqual(binding.latest_recorded_status, IdentityBindingStatusEvent.STATUS_VERIFIED)

    def test_revoked_binding_is_terminal(self):
        binding = self.make_binding()
        record_binding_status_transition(
            binding=binding, to_status=IdentityBindingStatusEvent.STATUS_REVOKED,
            actor_account=self.user, actor_display_name="Identity Administrator",
            reason="ILLUSTRATIVE: binding withdrawn.",
        )
        with self.assertRaises(IdentityBindingError):
            self.verify(binding)
        self.assertEqual(binding.latest_recorded_status, IdentityBindingStatusEvent.STATUS_REVOKED)

    def test_status_events_are_immutable(self):
        binding = self.make_binding()
        event = binding.status_events.get()
        event.reason = "silently altered"
        with self.assertRaises(ValidationError):
            event.save()
        with self.assertRaises(ValidationError):
            event.delete()

    def test_binding_and_policy_must_share_project(self):
        binding = self.make_binding()
        with self.assertRaises(IdentityBindingError):
            self.verify(binding, identity_policy=self.make_policy(self.other_project_id))

    def test_policy_with_unresolved_effective_boundaries_cannot_verify(self):
        binding = self.make_binding()
        policy = IdentityPolicyReference.objects.create(
            project_id=self.project_id, policy_code="DATED-POLICY", revision_label="v1",
            policy_content={
                "authorised_verifiers": [{
                    "individual_id": str(self.verifier.individual_id),
                    "account_user_id": str(self.verifier_user.pk),
                }],
                "required_evidence_types": ["appointment_record", "account_control_record"],
            },
            source_reference="ILLUSTRATIVE: policy with unresolved boundary wording",
            effective_until=self.now + timedelta(days=10), created_by=self.user,
        )
        with self.assertRaises(IdentityBindingError):
            self.verify(binding, identity_policy=policy)

    def test_policy_revision_is_immutable(self):
        policy = self.make_policy()
        policy.policy_content = {"authorised_verifier_identity_ids": []}
        with self.assertRaises(ValidationError):
            policy.save()
        with self.assertRaises(ValidationError):
            policy.delete()

    def test_status_transition_must_match_latest_event(self):
        binding = self.make_binding()
        invalid = IdentityBindingStatusEvent(
            project_id=self.project_id, binding=binding,
            from_status=IdentityBindingStatusEvent.STATUS_VERIFIED,
            to_status=IdentityBindingStatusEvent.STATUS_REVOKED,
            actor_account=self.user, actor_kind="individual",
            actor_display_name="Identity Administrator", reason="ILLUSTRATIVE invalid transition",
            occurred_at=self.now,
        )
        with self.assertRaises(ValidationError):
            invalid.save()

    def test_account_binding_project_scope_is_required(self):
        with self.assertRaises(ValidationError):
            self.make_binding(project_id=None)
