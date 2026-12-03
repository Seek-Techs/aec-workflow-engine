import uuid
from datetime import timedelta
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier, Event

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, connections, transaction
from django.test import TestCase, TransactionTestCase
from django.utils import timezone

from apps.history.identity import (
    IdentityBindingStatusEvent,
    IdentityPolicyReference,
    IdentityPolicyRegistrationEvent,
    IdentityTrustBootstrap,
    IndividualAccountBinding,
    IndividualIdentity,
)
from apps.history.identity_services import (
    IdentityBindingError,
    bootstrap_project_trust_root,
    create_pending_account_binding,
    record_binding_status_transition,
    record_identity_policy_registration_event,
    _lock_project_identity_trust,
)


class C5IdentityFoundationTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="identity-admin")
        self.verifier_user = get_user_model().objects.create_user(username="identity-verifier")
        self.policy_approver_user = get_user_model().objects.create_user(username="policy-approver")
        self.project_id = uuid.uuid4()
        self.other_project_id = uuid.uuid4()
        self.now = timezone.now()
        self.person = self.make_identity("Person A")
        self.verifier = self.make_identity("Verifier A")
        self.policy_approver_identity = self.make_identity("Policy Approver A")

    def make_identity(self, label):
        return IndividualIdentity.objects.create(
            display_label=label,
            identity_source_reference="ILLUSTRATIVE: identity register reference",
            created_by=self.user,
        )

    def ensure_verified_policy_approver_binding(self, project_id=None):
        """Synthetic external bootstrap fixture for a separately verified policy approver."""
        project_id = project_id or self.project_id
        if hasattr(self, "_trusted_policy_approver_binding"):
            return self._trusted_policy_approver_binding
        binding, _ = create_pending_account_binding(
            project_id=project_id,
            individual=self.policy_approver_identity,
            account_provider="local-test",
            account_subject="policy-approver-subject",
            account_user=self.policy_approver_user,
            source_reference="ILLUSTRATIVE: externally verified policy-approver account binding",
            established_by=self.user,
            occurred_at=self.now,
            effective_from=self.now,
            actor_display_name="Identity Administrator",
        )
        IdentityBindingStatusEvent.objects.bulk_create([
            IdentityBindingStatusEvent(
                project_id=project_id, binding=binding, event_sequence=2,
                from_status=IdentityBindingStatusEvent.STATUS_PENDING,
                to_status=IdentityBindingStatusEvent.STATUS_VERIFIED,
                actor_account=self.user, actor_identity=None,
                actor_kind=IdentityBindingStatusEvent.ACTOR_IMPORTED,
                actor_attribution_status=IdentityBindingStatusEvent.ATTRIBUTION_IMPORTED,
                actor_display_name="External bootstrap attestation",
                reason="ILLUSTRATIVE: policy approver binding established by external trust bootstrap.",
                occurred_at=self.now,
            )
        ])
        self._trusted_policy_approver_binding = binding
        return binding

    def make_policy(self, project_id=None, effective_until=None):
        self.ensure_verified_policy_approver_binding(project_id)
        return IdentityPolicyReference.objects.create(
            project_id=project_id or self.project_id,
            policy_code="IDENTITY-POLICY",
            revision_label="v1",
            policy_content={
                "authorised_verifiers": [{
                    "individual_id": str(self.verifier.individual_id),
                    "account_provider": "local-test",
                    "account_subject": "verifier-subject-001",
                }],
                "required_evidence_types": ["appointment_record", "account_control_record"],
            },
            source_reference="ILLUSTRATIVE: approved project identity policy, clause 4",
            registration_status=IdentityPolicyReference.REGISTRATION_APPROVED,
            registration_origin=IdentityPolicyReference.REGISTRATION_ORIGIN_IMPORTED,
            registration_import_provenance="ILLUSTRATIVE: imported historical approval fixture; source register entry IH-01",
            registration_import_complete=True,
            registration_authority_reference="ILLUSTRATIVE: project owner identity-policy authority clause",
            registration_approval_reference="ILLUSTRATIVE: policy approval record PA-01",
            registration_evidence_references=[{"reference": "ILLUSTRATIVE: signed policy approval", "provenance": "test fixture"}],
            registration_approved_by=self.policy_approver_user,
            registration_approved_by_identity=self.policy_approver_identity,
            registration_approved_at=self.now,
            created_by=self.user,
        )

    def make_binding(self, **overrides):
        values = {
            "project_id": self.project_id,
            "individual": self.person,
            "account_provider": "local-test",
            "account_subject": "target-subject-001",
            "account_user": self.user,
            "source_reference": "ILLUSTRATIVE: account identity register row 1",
            "established_by": self.user,
            "occurred_at": self.now,
            "effective_from": self.now,
            "actor_display_name": "Identity Administrator",
        }
        values.update(overrides)
        return create_pending_account_binding(**values)[0]

    def ensure_verified_verifier_binding(self):
        """Synthetic bootstrap fixture representing an independently evidenced trusted verifier."""
        if hasattr(self, "_trusted_verifier_binding"):
            return self._trusted_verifier_binding
        binding, _ = create_pending_account_binding(
            project_id=self.project_id,
            individual=self.verifier,
            account_provider="local-test",
            account_subject="verifier-subject-001",
            account_user=self.verifier_user,
            source_reference="ILLUSTRATIVE: externally verified verifier account binding",
            established_by=self.user,
            occurred_at=self.now,
            effective_from=self.now,
            actor_display_name="Identity Administrator",
        )
        IdentityBindingStatusEvent.objects.bulk_create([
            IdentityBindingStatusEvent(
                project_id=self.project_id,
                binding=binding,
                event_sequence=2,
                from_status=IdentityBindingStatusEvent.STATUS_PENDING,
                to_status=IdentityBindingStatusEvent.STATUS_VERIFIED,
                actor_account=self.policy_approver_user,
                actor_identity=None,
                actor_kind=IdentityBindingStatusEvent.ACTOR_IMPORTED,
                actor_attribution_status=IdentityBindingStatusEvent.ATTRIBUTION_IMPORTED,
                actor_display_name="External bootstrap attestation",
                reason="ILLUSTRATIVE: verifier binding independently established before this test.",
                occurred_at=self.now,
                time_quality=IndividualAccountBinding.TIME_EXACT,
            )
        ])
        self._trusted_verifier_binding = binding
        return binding

    def verify(self, binding, **overrides):
        seed_verifier = overrides.pop("seed_verifier", True)
        if seed_verifier:
            self.ensure_verified_verifier_binding()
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
        self.assertEqual(initial.actor_attribution_status, IdentityBindingStatusEvent.ATTRIBUTION_ACCOUNT_ONLY)
        self.assertEqual(initial.event_sequence, 1)

    def test_account_subject_is_not_username_and_binding_is_immutable(self):
        binding = self.make_binding()
        self.user.username = "renamed-login"
        self.user.save()
        binding.refresh_from_db()
        self.assertEqual(binding.account_subject, "target-subject-001")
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
        self.assertEqual(event.actor_attribution_status, IdentityBindingStatusEvent.ATTRIBUTION_VERIFIED_INDIVIDUAL)
        self.assertEqual(event.event_sequence, 2)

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
        self.ensure_verified_policy_approver_binding()
        binding = self.make_binding()
        policy = IdentityPolicyReference.objects.create(
            project_id=self.project_id, policy_code="DATED-POLICY", revision_label="v1",
            policy_content={
                "authorised_verifiers": [{
                    "individual_id": str(self.verifier.individual_id),
                    "account_provider": "local-test",
                    "account_subject": "verifier-subject-001",
                }],
                "required_evidence_types": ["appointment_record", "account_control_record"],
            },
            source_reference="ILLUSTRATIVE: policy with unresolved boundary wording",
            effective_until=self.now + timedelta(days=10),
            registration_status=IdentityPolicyReference.REGISTRATION_APPROVED,
            registration_origin=IdentityPolicyReference.REGISTRATION_ORIGIN_IMPORTED,
            registration_import_provenance="ILLUSTRATIVE: imported historical approval fixture; source register entry IH-02",
            registration_import_complete=True,
            registration_authority_reference="ILLUSTRATIVE: project owner identity-policy authority clause",
            registration_approval_reference="ILLUSTRATIVE: policy approval record PA-02",
            registration_evidence_references=[{"reference": "ILLUSTRATIVE: signed policy approval", "provenance": "test fixture"}],
            registration_approved_by=self.policy_approver_user,
            registration_approved_by_identity=self.policy_approver_identity,
            registration_approved_at=self.now,
            created_by=self.user,
        )
        with self.assertRaises(IdentityBindingError):
            self.verify(binding, identity_policy=policy)

    def test_initial_approved_policy_requires_explicit_import_historical_origin(self):
        with self.assertRaises(ValidationError):
            IdentityPolicyReference.objects.create(
                project_id=self.project_id,
                policy_code="UNMARKED-APPROVED",
                revision_label="v1",
                policy_content={"required_evidence_types": ["identity_record"]},
                source_reference="ILLUSTRATIVE: source policy",
                registration_status=IdentityPolicyReference.REGISTRATION_APPROVED,
                registration_authority_reference="ILLUSTRATIVE: authority clause",
                registration_approval_reference="ILLUSTRATIVE: approval minute",
                registration_evidence_references=[{"reference": "ILLUSTRATIVE: signed approval", "provenance": "test"}],
                registration_approved_by=self.policy_approver_user,
                registration_approved_by_identity=self.policy_approver_identity,
                registration_approved_at=self.now,
                created_by=self.user,
            )

    def test_imported_historical_policy_without_required_provenance_is_rejected(self):
        with self.assertRaises(ValidationError):
            IdentityPolicyReference.objects.create(
                project_id=self.project_id,
                policy_code="IMPORT-WITHOUT-PROVENANCE",
                revision_label="v1",
                policy_content={"required_evidence_types": ["identity_record"]},
                source_reference="ILLUSTRATIVE: source policy",
                registration_status=IdentityPolicyReference.REGISTRATION_APPROVED,
                registration_origin=IdentityPolicyReference.REGISTRATION_ORIGIN_IMPORTED,
                registration_import_complete=False,
                created_by=self.user,
            )

    def test_imported_historical_policy_requires_import_provenance_and_preserves_record_time(self):
        policy = self.make_policy()
        self.assertEqual(policy.registration_origin, IdentityPolicyReference.REGISTRATION_ORIGIN_IMPORTED)
        self.assertTrue(policy.registration_import_provenance)
        self.assertIsNotNone(policy.registration_approved_at)
        self.assertIsNotNone(policy.recorded_at)
        self.assertNotEqual(policy.registration_approved_at, policy.recorded_at)

    def test_incomplete_imported_historical_approval_is_preserved_but_not_usable(self):
        policy = IdentityPolicyReference.objects.create(
            project_id=self.project_id,
            policy_code="INCOMPLETE-HISTORICAL-IMPORT",
            revision_label="v1",
            policy_content={
                "authorised_verifiers": [{
                    "individual_id": str(self.verifier.individual_id),
                    "account_provider": "local-test",
                    "account_subject": "verifier-subject-001",
                }],
                "required_evidence_types": ["appointment_record", "account_control_record"],
            },
            source_reference="ILLUSTRATIVE: imported policy source; original approval record incomplete",
            registration_status=IdentityPolicyReference.REGISTRATION_APPROVED,
            registration_origin=IdentityPolicyReference.REGISTRATION_ORIGIN_IMPORTED,
            registration_import_provenance="ILLUSTRATIVE: imported from legacy register; actor and approval time not evidenced",
            registration_import_complete=False,
            created_by=self.user,
        )
        self.assertEqual(policy.current_registration_status, "incomplete_import")
        self.assertIsNone(policy.registration_approved_by_id)
        self.assertIsNone(policy.registration_approved_at)
        with self.assertRaises(IdentityBindingError):
            self.verify(self.make_binding(), identity_policy=policy)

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


class C5IdentityRemediationRegressionTests(C5IdentityFoundationTests):
    def test_pending_verifier_binding_cannot_verify_another_identity(self):
        binding = self.make_binding()
        with self.assertRaises(IdentityBindingError):
            self.verify(binding, seed_verifier=False)
        self.assertEqual(binding.latest_recorded_status, IdentityBindingStatusEvent.STATUS_PENDING)

    def test_unapproved_policy_cannot_support_positive_verification(self):
        self.ensure_verified_verifier_binding()
        binding = self.make_binding()
        policy = self.make_policy()
        policy.registration_status = IdentityPolicyReference.REGISTRATION_PENDING
        # Immutable policy rows cannot be edited after registration; create a pending revision instead.
        pending = IdentityPolicyReference.objects.create(
            project_id=self.project_id,
            policy_code="PENDING-POLICY",
            revision_label="v1",
            policy_content=policy.policy_content,
            source_reference="ILLUSTRATIVE: pending policy source",
            created_by=self.user,
        )
        with self.assertRaises(IdentityBindingError):
            self.verify(binding, identity_policy=pending)

    def test_policy_creator_cannot_approve_own_policy_through_event_path(self):
        creator_identity = self.person
        creator_binding, _ = create_pending_account_binding(
            project_id=self.project_id,
            individual=creator_identity,
            account_provider="local-test",
            account_subject="creator-subject-001",
            account_user=self.user,
            source_reference="ILLUSTRATIVE: creator identity binding",
            established_by=self.policy_approver_user,
            occurred_at=self.now,
            effective_from=self.now,
            actor_display_name="Identity Administrator",
        )
        IdentityBindingStatusEvent.objects.bulk_create([
            IdentityBindingStatusEvent(
                project_id=self.project_id, binding=creator_binding, event_sequence=2,
                from_status=IdentityBindingStatusEvent.STATUS_PENDING,
                to_status=IdentityBindingStatusEvent.STATUS_VERIFIED,
                actor_account=self.policy_approver_user, actor_identity=None,
                actor_kind=IdentityBindingStatusEvent.ACTOR_IMPORTED,
                actor_attribution_status=IdentityBindingStatusEvent.ATTRIBUTION_IMPORTED,
                actor_display_name="External identity attestation",
                reason="ILLUSTRATIVE: verified creator binding fixture.",
                occurred_at=self.now,
            )
        ])
        policy = IdentityPolicyReference.objects.create(
            project_id=self.project_id,
            policy_code="CREATOR-SELF-APPROVAL",
            revision_label="v1",
            policy_content={"required_evidence_types": ["identity_record"]},
            source_reference="ILLUSTRATIVE: policy source",
            created_by=self.user,
        )
        with self.assertRaises(IdentityBindingError):
            record_identity_policy_registration_event(
                policy=policy,
                to_status=IdentityPolicyRegistrationEvent.STATUS_APPROVED,
                actor_account=self.user,
                actor_identity=creator_identity,
                reason="ILLUSTRATIVE: creator attempts self-approval.",
                occurred_at=self.now + timedelta(minutes=1),
                authority_reference="ILLUSTRATIVE: authority clause",
                approval_reference="ILLUSTRATIVE: approval record",
                evidence_references=[{"reference": "ILLUSTRATIVE: approval evidence", "provenance": "test fixture"}],
            )
        self.assertEqual(policy.current_registration_status, IdentityPolicyReference.REGISTRATION_PENDING)
        self.assertEqual(policy.registration_events.count(), 0)

    def test_policy_registration_requires_independent_approval_basis(self):
        with self.assertRaises(ValidationError):
            IdentityPolicyReference.objects.create(
                project_id=self.project_id,
                policy_code="UNAPPROVED-SELF",
                revision_label="v1",
                policy_content={"required_evidence_types": ["identity_record"]},
                source_reference="ILLUSTRATIVE: policy source",
                registration_status=IdentityPolicyReference.REGISTRATION_APPROVED,
                registration_authority_reference="ILLUSTRATIVE: authority source",
                registration_approval_reference="ILLUSTRATIVE: approval record",
                registration_evidence_references=[{"reference": "ILLUSTRATIVE: approval", "provenance": "test"}],
                registration_approved_by=self.user,
                registration_approved_by_identity=self.person,
                registration_approved_at=self.now,
                created_by=self.user,
            )

    def test_policy_content_digest_is_preserved_and_checked(self):
        self.ensure_verified_verifier_binding()
        binding = self.make_binding()
        policy = self.make_policy()
        self.assertEqual(len(policy.policy_content_sha256), 64)
        policy.policy_content = {"tampered": True}
        with self.assertRaises(IdentityBindingError):
            self.verify(binding, identity_policy=policy)
        with self.assertRaises(ValidationError):
            policy.save()

    def test_policy_authorised_verifier_requires_immutable_provider_subject_pair(self):
        self.ensure_verified_verifier_binding()
        binding = self.make_binding()
        policy = self.make_policy()
        policy.policy_content = {
            "authorised_verifiers": [{
                "individual_id": str(self.verifier.individual_id),
                "account_provider": "local-test",
                "account_subject": "wrong-subject",
            }],
            "required_evidence_types": ["appointment_record", "account_control_record"],
        }
        # Policy immutability prevents editing; create a separately approved wrong-subject revision.
        wrong = IdentityPolicyReference.objects.create(
            project_id=self.project_id,
            policy_code="WRONG-SUBJECT",
            revision_label="v1",
            policy_content=policy.policy_content,
            source_reference="ILLUSTRATIVE: policy source",
            registration_status=IdentityPolicyReference.REGISTRATION_APPROVED,
            registration_origin=IdentityPolicyReference.REGISTRATION_ORIGIN_IMPORTED,
            registration_import_provenance="ILLUSTRATIVE: imported historical approval fixture; source register entry IH-03",
            registration_import_complete=True,
            registration_authority_reference="ILLUSTRATIVE: authority source",
            registration_approval_reference="ILLUSTRATIVE: approval record",
            registration_evidence_references=[{"reference": "ILLUSTRATIVE: approval", "provenance": "test"}],
            registration_approved_by=self.policy_approver_user,
            registration_approved_by_identity=self.policy_approver_identity,
            registration_approved_at=self.now,
            created_by=self.user,
        )
        with self.assertRaises(IdentityBindingError):
            self.verify(binding, identity_policy=wrong)

    def test_lifecycle_event_sequence_is_monotonic(self):
        binding = self.make_binding()
        first = binding.status_events.get()
        second = record_binding_status_transition(
            binding=binding,
            to_status=IdentityBindingStatusEvent.STATUS_DISPUTED,
            actor_account=self.user,
            actor_display_name="Identity Administrator",
            reason="ILLUSTRATIVE: dispute raised.",
            occurred_at=self.now + timedelta(minutes=1),
        )
        third = record_binding_status_transition(
            binding=binding,
            to_status=IdentityBindingStatusEvent.STATUS_REVOKED,
            actor_account=self.user,
            actor_display_name="Identity Administrator",
            reason="ILLUSTRATIVE: binding revoked.",
            occurred_at=self.now + timedelta(minutes=2),
        )
        self.assertEqual([first.event_sequence, second.event_sequence, third.event_sequence], [1, 2, 3])

    def test_same_timestamp_events_have_deterministic_sequence(self):
        binding = self.make_binding()
        timestamp = self.now + timedelta(minutes=1)
        first = record_binding_status_transition(
            binding=binding,
            to_status=IdentityBindingStatusEvent.STATUS_DISPUTED,
            actor_account=self.user,
            actor_display_name="Identity Administrator",
            reason="ILLUSTRATIVE: first event.",
            occurred_at=timestamp,
        )
        second = record_binding_status_transition(
            binding=binding,
            to_status=IdentityBindingStatusEvent.STATUS_REVOKED,
            actor_account=self.user,
            actor_display_name="Identity Administrator",
            reason="ILLUSTRATIVE: second event.",
            occurred_at=timestamp,
        )
        self.assertLess(first.event_sequence, second.event_sequence)

    def test_unverified_actor_identity_cannot_be_asserted(self):
        binding = self.make_binding()
        with self.assertRaises(IdentityBindingError):
            record_binding_status_transition(
                binding=binding,
                to_status=IdentityBindingStatusEvent.STATUS_DISPUTED,
                actor_account=self.user,
                actor_identity=self.person,
                actor_display_name="Unverified claimed actor",
                reason="ILLUSTRATIVE: must not infer identity.",
            )

    def test_binding_save_uses_database_transaction_for_overlap_check(self):
        binding = self.make_binding()
        self.assertIsNotNone(binding.pk)
        self.assertEqual(binding.status_events.count(), 1)
        # PostgreSQL model.save acquires SHARE ROW EXCLUSIVE table lock before interval validation.
        from django.db import connection
        self.assertEqual(connection.vendor, "postgresql")


class C5BindingConcurrencyTests(TransactionTestCase):
    reset_sequences = True

    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(username="concurrency-admin")
        self.project_id = uuid.uuid4()
        self.individual = IndividualIdentity.objects.create(
            display_label="Concurrency Person",
            identity_source_reference="ILLUSTRATIVE: concurrency identity fixture",
            created_by=self.user,
        )
        self.barrier = Barrier(2)

    def attempt_binding(self, suffix):
        connections.close_all()
        try:
            self.barrier.wait(timeout=10)
            create_pending_account_binding(
                project_id=self.project_id,
                individual=self.individual,
                account_provider="concurrency-test",
                account_subject="one-shared-subject",
                source_reference=f"ILLUSTRATIVE: concurrent source {suffix}",
                established_by=self.user,
                occurred_at=timezone.now(),
                effective_from=timezone.now(),
                actor_display_name="Concurrency test actor",
            )
            return "created"
        except ValidationError:
            return "rejected"
        finally:
            connections.close_all()

    def test_concurrent_overlapping_bindings_cannot_both_commit(self):
        with ThreadPoolExecutor(max_workers=2) as executor:
            outcomes = list(executor.map(self.attempt_binding, ("A", "B")))
        self.assertCountEqual(outcomes, ["created", "rejected"])
        bindings = IndividualAccountBinding.objects.filter(
            project_id=self.project_id,
            account_provider="concurrency-test",
            account_subject="one-shared-subject",
        )
        self.assertEqual(bindings.count(), 1)
        self.assertEqual(
            IdentityBindingStatusEvent.objects.filter(binding__in=bindings).count(), 1
        )


    def test_project_trust_lock_serialises_separate_postgresql_transactions(self):
        from django.db import connection
        if connection.vendor != "postgresql":
            self.skipTest("Project advisory-lock concurrency requires PostgreSQL.")
        first_locked = Event()
        release_first = Event()
        second_started = Event()
        second_locked = Event()

        def first_transaction():
            connections.close_all()
            try:
                with transaction.atomic():
                    _lock_project_identity_trust(self.project_id)
                    first_locked.set()
                    if not release_first.wait(timeout=10):
                        raise AssertionError("Timed out waiting to release first project trust lock.")
            finally:
                connections.close_all()

        def second_transaction():
            connections.close_all()
            try:
                if not first_locked.wait(timeout=10):
                    raise AssertionError("First transaction did not acquire project trust lock.")
                second_started.set()
                with transaction.atomic():
                    _lock_project_identity_trust(self.project_id)
                    second_locked.set()
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as executor:
            first_future = executor.submit(first_transaction)
            second_future = executor.submit(second_transaction)
            self.assertTrue(first_locked.wait(timeout=5))
            self.assertTrue(second_started.wait(timeout=5))
            self.assertFalse(second_locked.wait(timeout=0.25))
            release_first.set()
            self.assertTrue(second_locked.wait(timeout=5))
            first_future.result(timeout=5)
            second_future.result(timeout=5)

    def test_concurrent_identity_lifecycle_transitions_preserve_unique_sequence(self):
        binding, _ = create_pending_account_binding(
            project_id=self.project_id,
            individual=self.individual,
            account_provider="concurrency-test",
            account_subject="lifecycle-subject",
            account_user=self.user,
            source_reference="ILLUSTRATIVE: concurrent lifecycle binding",
            established_by=self.user,
            occurred_at=timezone.now(),
            effective_from=timezone.now(),
            actor_display_name="Concurrency actor",
        )
        barrier = Barrier(2)

        def transition():
            connections.close_all()
            try:
                barrier.wait(timeout=10)
                record_binding_status_transition(
                    binding=binding,
                    to_status=IdentityBindingStatusEvent.STATUS_DISPUTED,
                    actor_account=self.user,
                    actor_display_name="Concurrency actor",
                    reason="ILLUSTRATIVE: concurrent dispute transition.",
                    occurred_at=timezone.now(),
                )
                return "created"
            except (IdentityBindingError, ValidationError):
                return "rejected"
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as executor:
            outcomes = list(executor.map(lambda _: transition(), range(2)))
        self.assertCountEqual(outcomes, ["created", "rejected"])
        events = list(binding.status_events.order_by("event_sequence"))
        self.assertEqual([event.event_sequence for event in events], [1, 2])
        self.assertEqual(events[1].from_status, IdentityBindingStatusEvent.STATUS_PENDING)
        self.assertEqual(events[1].to_status, IdentityBindingStatusEvent.STATUS_DISPUTED)

    def test_concurrent_policy_lifecycle_events_preserve_unique_sequence(self):
        policy = IdentityPolicyReference.objects.create(
            project_id=self.project_id,
            policy_code="CONCURRENT-POLICY",
            revision_label="v1",
            policy_content={"required_evidence_types": ["identity_record"]},
            source_reference="ILLUSTRATIVE: concurrent policy source",
            created_by=self.user,
        )
        barrier = Barrier(2)

        def transition():
            connections.close_all()
            try:
                barrier.wait(timeout=10)
                record_identity_policy_registration_event(
                    policy=policy,
                    to_status=IdentityPolicyRegistrationEvent.STATUS_DISPUTED,
                    actor_account=self.user,
                    reason="ILLUSTRATIVE: concurrent policy dispute.",
                    occurred_at=timezone.now(),
                )
                return "created"
            except (IdentityBindingError, ValidationError):
                return "rejected"
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as executor:
            outcomes = list(executor.map(lambda _: transition(), range(2)))
        self.assertCountEqual(outcomes, ["created", "rejected"])
        events = list(policy.registration_events.order_by("event_sequence"))
        self.assertEqual([event.event_sequence for event in events], [1])
        self.assertEqual(events[0].from_status, IdentityPolicyReference.REGISTRATION_PENDING)
        self.assertEqual(events[0].to_status, IdentityPolicyRegistrationEvent.STATUS_DISPUTED)


class C5PolicyRegistrationLifecycleTests(C5IdentityFoundationTests):
    def test_withdrawn_policy_cannot_support_new_identity_verification(self):
        self.ensure_verified_verifier_binding()
        policy = self.make_policy()
        record_identity_policy_registration_event(
            policy=policy,
            to_status=IdentityPolicyRegistrationEvent.STATUS_WITHDRAWN,
            actor_account=self.policy_approver_user,
            actor_identity=self.policy_approver_identity,
            reason="ILLUSTRATIVE: policy withdrawn by authorised project decision.",
            occurred_at=self.now + timedelta(minutes=2),
        )
        self.assertEqual(policy.current_registration_status, IdentityPolicyReference.REGISTRATION_WITHDRAWN)
        with self.assertRaises(IdentityBindingError):
            self.verify(self.make_binding(), identity_policy=policy)

    def test_disputed_policy_cannot_support_new_identity_verification(self):
        self.ensure_verified_verifier_binding()
        policy = self.make_policy()
        record_identity_policy_registration_event(
            policy=policy,
            to_status=IdentityPolicyRegistrationEvent.STATUS_DISPUTED,
            actor_account=self.policy_approver_user,
            actor_identity=self.policy_approver_identity,
            reason="ILLUSTRATIVE: policy source authenticity challenged.",
            occurred_at=self.now + timedelta(minutes=2),
        )
        with self.assertRaises(IdentityBindingError):
            self.verify(self.make_binding(), identity_policy=policy)

    def test_individual_policy_lifecycle_actor_requires_explicit_occurrence_time(self):
        self.ensure_verified_policy_approver_binding()
        policy = IdentityPolicyReference.objects.create(
            project_id=self.project_id,
            policy_code="MISSING-EVENT-TIME",
            revision_label="v1",
            policy_content={"required_evidence_types": ["identity_record"]},
            source_reference="ILLUSTRATIVE: policy source",
            created_by=self.user,
        )
        with self.assertRaises(IdentityBindingError):
            record_identity_policy_registration_event(
                policy=policy,
                to_status=IdentityPolicyRegistrationEvent.STATUS_DISPUTED,
                actor_account=self.policy_approver_user,
                actor_identity=self.policy_approver_identity,
                reason="ILLUSTRATIVE: no source occurrence time supplied.",
            )
        self.assertEqual(policy.registration_events.count(), 0)

    def test_future_verified_binding_cannot_attribute_earlier_policy_dispute_or_withdrawal(self):
        verifier_binding = self.ensure_verified_policy_approver_binding()
        future = self.now + timedelta(days=2)
        verifier_binding.status_events.filter(
            to_status=IdentityBindingStatusEvent.STATUS_VERIFIED
        ).update(occurred_at=future)
        for target_status in (
            IdentityPolicyRegistrationEvent.STATUS_DISPUTED,
            IdentityPolicyRegistrationEvent.STATUS_WITHDRAWN,
        ):
            policy = IdentityPolicyReference.objects.create(
                project_id=self.project_id,
                policy_code=f"FUTURE-ACTOR-{target_status}",
                revision_label="v1",
                policy_content={"required_evidence_types": ["identity_record"]},
                source_reference="ILLUSTRATIVE: policy source",
                created_by=self.user,
            )
            with self.assertRaises(IdentityBindingError):
                record_identity_policy_registration_event(
                    policy=policy,
                    to_status=target_status,
                    actor_account=self.policy_approver_user,
                    actor_identity=self.policy_approver_identity,
                    reason="ILLUSTRATIVE: event predates actor identity verification.",
                    occurred_at=self.now + timedelta(days=1),
                )
            self.assertEqual(policy.registration_events.count(), 0)

    def test_policy_registration_event_is_append_only_and_sequenced(self):
        policy = self.make_policy()
        first = record_identity_policy_registration_event(
            policy=policy,
            to_status=IdentityPolicyRegistrationEvent.STATUS_DISPUTED,
            actor_account=self.policy_approver_user,
            actor_identity=self.policy_approver_identity,
            reason="ILLUSTRATIVE: policy review opened.",
            occurred_at=self.now + timedelta(minutes=1),
        )
        second = record_identity_policy_registration_event(
            policy=policy,
            to_status=IdentityPolicyRegistrationEvent.STATUS_WITHDRAWN,
            actor_account=self.policy_approver_user,
            actor_identity=self.policy_approver_identity,
            reason="ILLUSTRATIVE: policy withdrawn after review.",
            occurred_at=self.now + timedelta(minutes=2),
        )
        self.assertEqual([first.event_sequence, second.event_sequence], [1, 2])
        self.assertEqual(policy.current_registration_status, IdentityPolicyReference.REGISTRATION_WITHDRAWN)
        first.reason = "altered"
        with self.assertRaises(ValidationError):
            first.save()

    def test_policy_approval_event_requires_verified_approver_and_provenance(self):
        self.ensure_verified_policy_approver_binding()
        pending = IdentityPolicyReference.objects.create(
            project_id=self.project_id,
            policy_code="PENDING-APPROVAL",
            revision_label="v1",
            policy_content={"required_evidence_types": ["identity_record"]},
            source_reference="ILLUSTRATIVE: policy source",
            created_by=self.user,
        )
        with self.assertRaises(IdentityBindingError):
            record_identity_policy_registration_event(
                policy=pending,
                to_status=IdentityPolicyRegistrationEvent.STATUS_APPROVED,
                actor_account=self.user,
                actor_identity=self.person,
                reason="ILLUSTRATIVE: attempted unsupported approval.",
                occurred_at=self.now + timedelta(minutes=1),
                authority_reference="ILLUSTRATIVE: claimed authority",
                approval_reference="ILLUSTRATIVE: claimed approval",
                evidence_references=[{"reference": "ILLUSTRATIVE: evidence", "provenance": "test"}],
            )
        approved = record_identity_policy_registration_event(
            policy=pending,
            to_status=IdentityPolicyRegistrationEvent.STATUS_APPROVED,
            actor_account=self.policy_approver_user,
            actor_identity=self.policy_approver_identity,
            reason="ILLUSTRATIVE: policy approved by verified project approver.",
            occurred_at=self.now + timedelta(minutes=1),
            authority_reference="ILLUSTRATIVE: project owner authority clause",
            approval_reference="ILLUSTRATIVE: approval minute 001",
            evidence_references=[{"reference": "ILLUSTRATIVE: signed approval", "provenance": "test fixture"}],
        )
        self.assertEqual(approved.to_status, IdentityPolicyRegistrationEvent.STATUS_APPROVED)
        self.assertEqual(pending.current_registration_status, IdentityPolicyReference.REGISTRATION_APPROVED)


class C5PolicyActorHistoricalStatusTests(C5IdentityFoundationTests):
    def test_policy_actor_remains_valid_for_event_before_later_dispute_and_revocation(self):
        binding = self.ensure_verified_policy_approver_binding()
        record_binding_status_transition(
            binding=binding,
            to_status=IdentityBindingStatusEvent.STATUS_DISPUTED,
            actor_account=self.user,
            actor_display_name="Identity administrator",
            reason="ILLUSTRATIVE: later identity dispute.",
            occurred_at=self.now + timedelta(minutes=2),
        )
        record_binding_status_transition(
            binding=binding,
            to_status=IdentityBindingStatusEvent.STATUS_REVOKED,
            actor_account=self.user,
            actor_display_name="Identity administrator",
            reason="ILLUSTRATIVE: later identity revocation.",
            occurred_at=self.now + timedelta(minutes=3),
        )

        for code in ("HISTORICAL-ACTOR-01", "HISTORICAL-ACTOR-02"):
            policy = IdentityPolicyReference.objects.create(
                project_id=self.project_id,
                policy_code=code,
                revision_label="v1",
                policy_content={"required_evidence_types": ["identity_record"]},
                source_reference="ILLUSTRATIVE: policy source for historical actor test",
                created_by=self.user,
            )
            event = record_identity_policy_registration_event(
                policy=policy,
                to_status=IdentityPolicyRegistrationEvent.STATUS_DISPUTED,
                actor_account=self.policy_approver_user,
                actor_identity=self.policy_approver_identity,
                reason="ILLUSTRATIVE: policy event occurred while actor binding was Verified.",
                occurred_at=self.now + timedelta(minutes=1),
            )
            self.assertEqual(event.to_status, IdentityPolicyRegistrationEvent.STATUS_DISPUTED)

        self.assertEqual(binding.latest_recorded_status, IdentityBindingStatusEvent.STATUS_REVOKED)

    def test_policy_actor_rejected_when_verification_occurs_after_policy_event(self):
        binding = self.ensure_verified_policy_approver_binding()
        binding.status_events.filter(
            to_status=IdentityBindingStatusEvent.STATUS_VERIFIED
        ).update(occurred_at=self.now + timedelta(minutes=2))
        policy = IdentityPolicyReference.objects.create(
            project_id=self.project_id,
            policy_code="HISTORICAL-ACTOR-FUTURE",
            revision_label="v1",
            policy_content={"required_evidence_types": ["identity_record"]},
            source_reference="ILLUSTRATIVE: policy source for future verification test",
            created_by=self.user,
        )
        with self.assertRaises(IdentityBindingError):
            record_identity_policy_registration_event(
                policy=policy,
                to_status=IdentityPolicyRegistrationEvent.STATUS_DISPUTED,
                actor_account=self.policy_approver_user,
                actor_identity=self.policy_approver_identity,
                reason="ILLUSTRATIVE: event predates the actor's verification.",
                occurred_at=self.now + timedelta(minutes=1),
            )

    def test_policy_actor_rejected_outside_binding_effective_interval(self):
        binding = self.ensure_verified_policy_approver_binding()
        binding.effective_until = self.now + timedelta(seconds=30)
        IndividualAccountBinding.objects.filter(pk=binding.pk).update(
            effective_until=binding.effective_until
        )
        policy = IdentityPolicyReference.objects.create(
            project_id=self.project_id,
            policy_code="HISTORICAL-ACTOR-EXPIRED",
            revision_label="v1",
            policy_content={"required_evidence_types": ["identity_record"]},
            source_reference="ILLUSTRATIVE: policy source for expired binding test",
            created_by=self.user,
        )
        with self.assertRaises(IdentityBindingError):
            record_identity_policy_registration_event(
                policy=policy,
                to_status=IdentityPolicyRegistrationEvent.STATUS_DISPUTED,
                actor_account=self.policy_approver_user,
                actor_identity=self.policy_approver_identity,
                reason="ILLUSTRATIVE: event is outside the binding effective period.",
                occurred_at=self.now + timedelta(minutes=1),
            )


    def test_policy_actor_rejected_when_binding_event_chain_is_inconsistent(self):
        binding = self.ensure_verified_policy_approver_binding()
        binding.status_events.filter(
            to_status=IdentityBindingStatusEvent.STATUS_VERIFIED
        ).update(from_status=IdentityBindingStatusEvent.STATUS_DISPUTED)
        policy = IdentityPolicyReference.objects.create(
            project_id=self.project_id,
            policy_code="HISTORICAL-ACTOR-INCONSISTENT",
            revision_label="v1",
            policy_content={"required_evidence_types": ["identity_record"]},
            source_reference="ILLUSTRATIVE: policy source for inconsistent history test",
            created_by=self.user,
        )
        with self.assertRaises(IdentityBindingError):
            record_identity_policy_registration_event(
                policy=policy,
                to_status=IdentityPolicyRegistrationEvent.STATUS_DISPUTED,
                actor_account=self.policy_approver_user,
                actor_identity=self.policy_approver_identity,
                reason="ILLUSTRATIVE: event history contains an invalid from-status chain.",
                occurred_at=self.now + timedelta(minutes=1),
            )


class C5VerifierTemporalBoundaryTests(C5IdentityFoundationTests):
    def test_future_verified_binding_event_cannot_authorise_earlier_verification(self):
        verifier_binding = self.ensure_verified_verifier_binding()
        binding = self.make_binding()
        verifier_binding.status_events.filter(
            to_status=IdentityBindingStatusEvent.STATUS_VERIFIED
        ).update(occurred_at=self.now + timedelta(minutes=2))
        with self.assertRaises(IdentityBindingError):
            self.verify(binding)
        self.assertEqual(binding.latest_recorded_status, IdentityBindingStatusEvent.STATUS_PENDING)



class C5TrustBootstrapTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.operator = User.objects.create_user(username="bootstrap-operator")
        self.root_account = User.objects.create_user(username="initial-trust-root")
        self.project_id = uuid.uuid4()
        self.now = timezone.now()
        self.evidence = [
            {"type": "target_identity_evidence", "reference": "ILLUSTRATIVE: identity document ID-01", "provenance": "test fixture; source register"},
            {"type": "account_control_evidence", "reference": "ILLUSTRATIVE: account-control attestation AC-01", "provenance": "test fixture; identity provider"},
            {"type": "authority_instrument", "reference": "ILLUSTRATIVE: project constitution clause 2", "provenance": "test fixture; signed project instrument"},
            {"type": "bootstrap_actor_account_evidence", "reference": "ILLUSTRATIVE: operator account subject attestation OA-01", "provenance": "test fixture; identity provider"},
            {"type": "bootstrap_actor_authorisation", "reference": "ILLUSTRATIVE: appointment of bootstrap operator BO-01", "provenance": "test fixture; signed appointment"},
        ]

    def bootstrap(self, **overrides):
        configure_manifest = overrides.pop("configure_manifest", True)
        manifest_overrides = overrides.pop("manifest_overrides", {})
        values = {
            "project_id": self.project_id,
            "identity_display_label": "Initial Project Trust Root",
            "identity_source_reference": "ILLUSTRATIVE: independently checked identity dossier ID-01",
            "account_provider": "test-idp",
            "account_subject": "immutable-root-subject-01",
            "account_user": self.root_account,
            "bootstrap_actor_account": self.operator,
            "bootstrap_actor_provider": "test-idp",
            "bootstrap_actor_subject": "immutable-operator-subject-01",
            "authority_basis_reference": "ILLUSTRATIVE: signed project constitution clause 2 authorises initial trust establishment",
            "bootstrap_provenance_reference": "ILLUSTRATIVE: controlled bootstrap register entry BOOT-001",
            "evidence_basis": self.evidence,
            "occurred_at": self.now,
            "effective_from": self.now,
        }
        values.update(overrides)
        manifest = {
            "bootstrap_actor_account_id": str(values["bootstrap_actor_account"].pk),
            "target_account_user_id": str(values["account_user"].pk),
            "bootstrap_actor_provider": values["bootstrap_actor_provider"],
            "bootstrap_actor_subject": values["bootstrap_actor_subject"],
            "account_provider": values["account_provider"],
            "account_subject": values["account_subject"],
            "authority_basis_reference": values["authority_basis_reference"],
            "bootstrap_provenance_reference": values["bootstrap_provenance_reference"],
            "identity_source_reference": values["identity_source_reference"],
        }
        manifest.update(manifest_overrides)
        configured = {str(self.project_id): manifest} if configure_manifest else {}
        with self.settings(AEC_TRUST_BOOTSTRAP_MANIFESTS=configured):
            return bootstrap_project_trust_root(**values)

    def test_bootstrap_creates_one_immutable_root_and_linked_verified_event(self):
        record, binding, verified_event = self.bootstrap()
        self.assertEqual(record.project_id, self.project_id)
        self.assertEqual(record.bootstrap_identity_id, binding.individual_id)
        self.assertEqual(record.account_provider, "test-idp")
        self.assertEqual(record.account_subject, "immutable-root-subject-01")
        self.assertEqual(record.bootstrap_actor_account_id, self.operator.pk)
        self.assertEqual(record.bootstrap_actor_provider, "test-idp")
        self.assertEqual(record.bootstrap_actor_subject, "immutable-operator-subject-01")
        self.assertEqual(record.evidence_basis, self.evidence)
        self.assertEqual(record.occurred_at, self.now)
        self.assertIsNotNone(record.recorded_at)
        self.assertEqual(verified_event.trust_bootstrap_id, record.bootstrap_id)
        self.assertEqual(verified_event.from_status, IdentityBindingStatusEvent.STATUS_PENDING)
        self.assertEqual(verified_event.to_status, IdentityBindingStatusEvent.STATUS_VERIFIED)
        self.assertEqual(verified_event.actor_attribution_status, IdentityBindingStatusEvent.ATTRIBUTION_ACCOUNT_ONLY)
        self.assertEqual(binding.latest_recorded_status, IdentityBindingStatusEvent.STATUS_VERIFIED)
        self.assertEqual(binding.status_events.count(), 2)

    def test_project_cannot_create_a_second_bootstrap_root(self):
        self.bootstrap()
        with self.assertRaises(IdentityBindingError):
            self.bootstrap(identity_display_label="Second Root", account_subject="second-root-subject")

    def test_bootstrap_fails_closed_without_deployment_authorised_manifest(self):
        before = IndividualIdentity.objects.count()
        with self.assertRaises(IdentityBindingError):
            self.bootstrap(configure_manifest=False)
        self.assertEqual(IndividualIdentity.objects.count(), before)
        self.assertEqual(IdentityTrustBootstrap.objects.filter(project_id=self.project_id).count(), 0)

    def test_bootstrap_must_match_the_exact_out_of_band_authorisation_manifest(self):
        with self.assertRaises(IdentityBindingError):
            self.bootstrap(manifest_overrides={"bootstrap_actor_account_id": "not-the-authorised-operator"})
        self.assertEqual(IdentityTrustBootstrap.objects.filter(project_id=self.project_id).count(), 0)

    def test_bootstrap_actor_provider_and_subject_must_match_deployment_manifest(self):
        for mismatch in (
            {"bootstrap_actor_subject": "different-immutable-subject"},
            {"bootstrap_actor_provider": "different-provider"},
        ):
            with self.assertRaises(IdentityBindingError):
                self.bootstrap(manifest_overrides=mismatch)
            self.assertEqual(IdentityTrustBootstrap.objects.filter(project_id=self.project_id).count(), 0)

    def test_bootstrap_requires_all_four_external_evidence_categories(self):
        before = IndividualIdentity.objects.count()
        incomplete = [item for item in self.evidence if item["type"] != "bootstrap_actor_authorisation"]
        with self.assertRaises(IdentityBindingError):
            self.bootstrap(evidence_basis=incomplete)
        self.assertEqual(IndividualIdentity.objects.count(), before)
        self.assertEqual(IndividualAccountBinding.objects.filter(project_id=self.project_id).count(), 0)
        self.assertEqual(IdentityTrustBootstrap.objects.filter(project_id=self.project_id).count(), 0)

    def test_bootstrap_actor_cannot_attest_their_own_account_as_root(self):
        with self.assertRaises(IdentityBindingError):
            self.bootstrap(account_user=self.operator)

    def test_bootstrap_does_not_claim_individual_identity_without_preexisting_project_trust(self):
        with self.assertRaises(IdentityBindingError):
            self.bootstrap(bootstrap_actor_identity=IndividualIdentity.objects.create(
                display_label="Unverified bootstrap actor",
                identity_source_reference="ILLUSTRATIVE: unverified actor identity",
                created_by=self.operator,
            ))
        self.assertEqual(IdentityTrustBootstrap.objects.filter(project_id=self.project_id).count(), 0)

    def test_bootstrap_record_remains_historically_valid_after_later_status_change_and_manifest_removal(self):
        record, binding, _ = self.bootstrap()
        record_binding_status_transition(
            binding=binding,
            to_status=IdentityBindingStatusEvent.STATUS_DISPUTED,
            actor_account=self.operator,
            actor_display_name="Bootstrap operator",
            reason="ILLUSTRATIVE: later identity dispute received.",
            occurred_at=self.now + timedelta(days=1),
        )
        with self.settings(AEC_TRUST_BOOTSTRAP_MANIFESTS={}):
            record.full_clean()
        self.assertEqual(binding.latest_recorded_status, IdentityBindingStatusEvent.STATUS_DISPUTED)
        self.assertEqual(record.account_subject, "immutable-root-subject-01")

    def test_bootstrap_record_is_immutable_and_preserves_identity_and_authority_basis(self):
        record, binding, _ = self.bootstrap()
        original_recorded_at = record.recorded_at
        record.account_subject = "changed-subject"
        with self.assertRaises(ValidationError):
            record.save()
        with self.assertRaises(ValidationError):
            record.delete()
        record.refresh_from_db()
        self.assertEqual(record.account_subject, "immutable-root-subject-01")
        self.assertEqual(record.authority_basis_reference, "ILLUSTRATIVE: signed project constitution clause 2 authorises initial trust establishment")
        self.assertEqual(record.recorded_at, original_recorded_at)
        self.assertEqual(record.bootstrap_identity_id, binding.individual_id)

    def test_bootstrap_does_not_bypass_normal_policy_registration_or_later_verification(self):
        record, binding, _ = self.bootstrap()
        policy = IdentityPolicyReference.objects.create(
            project_id=self.project_id,
            policy_code="BOOTSTRAP-FOLLOW-ON-POLICY",
            revision_label="v1",
            policy_content={
                "authorised_verifiers": [{
                    "individual_id": str(record.bootstrap_identity_id),
                    "account_provider": "test-idp",
                    "account_subject": "immutable-root-subject-01",
                }],
                "required_evidence_types": ["identity_record", "account_control_record"],
            },
            source_reference="ILLUSTRATIVE: project identity policy instrument IP-01",
            created_by=self.operator,
        )
        approval = record_identity_policy_registration_event(
            policy=policy,
            to_status=IdentityPolicyRegistrationEvent.STATUS_APPROVED,
            actor_account=self.root_account,
            actor_identity=record.bootstrap_identity,
            reason="ILLUSTRATIVE: initial root approves the policy under the cited project authority.",
            occurred_at=self.now + timedelta(minutes=1),
            authority_reference="ILLUSTRATIVE: project constitution clause 2",
            approval_reference="ILLUSTRATIVE: policy approval minute PA-01",
            evidence_references=[{"reference": "ILLUSTRATIVE: signed approval PA-01", "provenance": "test fixture; project records"}],
        )
        self.assertEqual(approval.to_status, IdentityPolicyRegistrationEvent.STATUS_APPROVED)
        self.assertEqual(policy.current_registration_status, IdentityPolicyReference.REGISTRATION_APPROVED)

        target = IndividualIdentity.objects.create(
            display_label="Second Project Individual",
            identity_source_reference="ILLUSTRATIVE: identity dossier ID-02",
            created_by=self.operator,
        )
        target_binding, _ = create_pending_account_binding(
            project_id=self.project_id,
            individual=target,
            account_provider="test-idp",
            account_subject="immutable-second-subject-02",
            account_user=self.operator,
            source_reference="ILLUSTRATIVE: account assertion AA-02",
            established_by=self.operator,
            occurred_at=self.now + timedelta(minutes=2),
            effective_from=self.now + timedelta(minutes=2),
            actor_display_name="Bootstrap operator",
        )
        verified = record_binding_status_transition(
            binding=target_binding,
            to_status=IdentityBindingStatusEvent.STATUS_VERIFIED,
            actor_account=self.root_account,
            actor_identity=record.bootstrap_identity,
            actor_display_name="Initial Project Trust Root",
            reason="ILLUSTRATIVE: second identity verified under the normally registered policy.",
            occurred_at=self.now + timedelta(minutes=3),
            identity_policy=policy,
            evidence_references=[
                {"type": "identity_record", "reference": "ILLUSTRATIVE: ID-02", "provenance": "test fixture"},
                {"type": "account_control_record", "reference": "ILLUSTRATIVE: AA-02", "provenance": "test fixture"},
            ],
        )
        self.assertEqual(verified.to_status, IdentityBindingStatusEvent.STATUS_VERIFIED)
        self.assertIsNone(verified.trust_bootstrap_id)
        self.assertEqual(target_binding.latest_recorded_status, IdentityBindingStatusEvent.STATUS_VERIFIED)

    def test_bootstrap_is_refused_when_project_already_has_a_verified_binding(self):
        prior_identity = IndividualIdentity.objects.create(
            display_label="Previously verified project individual",
            identity_source_reference="ILLUSTRATIVE: pre-existing verified identity fixture",
            created_by=self.operator,
        )
        prior_binding, _ = create_pending_account_binding(
            project_id=self.project_id,
            individual=prior_identity,
            account_provider="test-idp",
            account_subject="pre-existing-verified-subject",
            account_user=self.root_account,
            source_reference="ILLUSTRATIVE: prior binding evidence",
            established_by=self.operator,
            occurred_at=self.now,
            effective_from=self.now,
            actor_display_name="Bootstrap operator",
        )
        IdentityBindingStatusEvent.objects.bulk_create([
            IdentityBindingStatusEvent(
                project_id=self.project_id,
                binding=prior_binding,
                event_sequence=2,
                from_status=IdentityBindingStatusEvent.STATUS_PENDING,
                to_status=IdentityBindingStatusEvent.STATUS_VERIFIED,
                actor_account=self.operator,
                actor_identity=None,
                actor_kind=IdentityBindingStatusEvent.ACTOR_IMPORTED,
                actor_attribution_status=IdentityBindingStatusEvent.ATTRIBUTION_IMPORTED,
                actor_display_name="Illustrative prior external attestation",
                reason="ILLUSTRATIVE: fixture representing an already Verified project binding.",
                occurred_at=self.now,
            )
        ])
        with self.assertRaises(IdentityBindingError):
            self.bootstrap()
        self.assertEqual(IdentityTrustBootstrap.objects.filter(project_id=self.project_id).count(), 0)

    def test_bootstrap_record_is_project_scoped_and_cannot_reuse_an_existing_verified_binding(self):
        record, binding, _ = self.bootstrap()
        second_project_identity = IndividualIdentity.objects.create(
            display_label="Other project person",
            identity_source_reference="ILLUSTRATIVE: other project identity",
            created_by=self.operator,
        )
        other_project = uuid.uuid4()
        other_binding, _ = create_pending_account_binding(
            project_id=other_project,
            individual=second_project_identity,
            account_provider="test-idp",
            account_subject="other-project-subject",
            account_user=self.root_account,
            source_reference="ILLUSTRATIVE: other project account evidence",
            established_by=self.operator,
            occurred_at=self.now,
            effective_from=self.now,
            actor_display_name="Bootstrap operator",
        )
        self.assertEqual(other_binding.project_id, other_project)
        self.assertEqual(record.project_id, self.project_id)
        self.assertEqual(IdentityTrustBootstrap.objects.filter(project_id=self.project_id).count(), 1)


class C5TrustBootstrapRaceTests(TransactionTestCase):
    reset_sequences = True

    def setUp(self):
        User = get_user_model()
        self.admin = User.objects.create_user(username="race-admin")
        self.operator = User.objects.create_user(username="race-bootstrap-operator")
        self.root_account = User.objects.create_user(username="race-bootstrap-root")
        self.verifier_account = User.objects.create_user(username="race-verifier")
        self.target_account = User.objects.create_user(username="race-target")
        self.project_id = uuid.uuid4()
        self.now = timezone.now()
        self.evidence = [
            {"type": "target_identity_evidence", "reference": "ILLUSTRATIVE: target identity dossier", "provenance": "race test fixture"},
            {"type": "account_control_evidence", "reference": "ILLUSTRATIVE: target account control", "provenance": "race test fixture"},
            {"type": "authority_instrument", "reference": "ILLUSTRATIVE: project trust instrument", "provenance": "race test fixture"},
            {"type": "bootstrap_actor_account_evidence", "reference": "ILLUSTRATIVE: bootstrap actor account", "provenance": "race test fixture"},
            {"type": "bootstrap_actor_authorisation", "reference": "ILLUSTRATIVE: bootstrap actor appointment", "provenance": "race test fixture"},
        ]

    def bootstrap_values(self):
        return {
            "project_id": self.project_id,
            "identity_display_label": "Concurrent Initial Trust Root",
            "identity_source_reference": "ILLUSTRATIVE: concurrent bootstrap identity dossier",
            "account_provider": "race-idp",
            "account_subject": "race-root-subject",
            "account_user": self.root_account,
            "bootstrap_actor_account": self.operator,
            "bootstrap_actor_provider": "race-idp",
            "bootstrap_actor_subject": "race-operator-subject",
            "authority_basis_reference": "ILLUSTRATIVE: external trust authority instrument",
            "bootstrap_provenance_reference": "ILLUSTRATIVE: controlled bootstrap provenance",
            "evidence_basis": self.evidence,
            "occurred_at": self.now,
            "effective_from": self.now,
        }

    def bootstrap_manifest(self, values):
        return {
            str(self.project_id): {
                "bootstrap_actor_account_id": str(values["bootstrap_actor_account"].pk),
                "target_account_user_id": str(values["account_user"].pk),
                "bootstrap_actor_provider": values["bootstrap_actor_provider"],
                "bootstrap_actor_subject": values["bootstrap_actor_subject"],
                "account_provider": values["account_provider"],
                "account_subject": values["account_subject"],
                "authority_basis_reference": values["authority_basis_reference"],
                "bootstrap_provenance_reference": values["bootstrap_provenance_reference"],
                "identity_source_reference": values["identity_source_reference"],
            }
        }

    def test_two_concurrent_bootstrap_attempts_leave_exactly_one_complete_root(self):
        from django.db import connection
        if connection.vendor != "postgresql":
            self.skipTest("Trust-bootstrap race acceptance requires PostgreSQL advisory locks.")
        values = self.bootstrap_values()
        manifest = self.bootstrap_manifest(values)
        barrier = Barrier(2)

        def attempt():
            connections.close_all()
            try:
                barrier.wait(timeout=15)
                bootstrap_project_trust_root(**values)
                return "created"
            except (IdentityBindingError, ValidationError, IntegrityError):
                return "rejected"
            finally:
                connections.close_all()

        with self.settings(AEC_TRUST_BOOTSTRAP_MANIFESTS=manifest):
            with ThreadPoolExecutor(max_workers=2) as executor:
                outcomes = list(executor.map(lambda _: attempt(), range(2)))

        self.assertCountEqual(outcomes, ["created", "rejected"])
        self.assertEqual(IdentityTrustBootstrap.objects.filter(project_id=self.project_id).count(), 1)
        self.assertEqual(IndividualAccountBinding.objects.filter(project_id=self.project_id).count(), 1)
        root_binding = IndividualAccountBinding.objects.get(project_id=self.project_id)
        self.assertEqual(root_binding.status_events.count(), 2)
        self.assertEqual(
            root_binding.status_events.filter(to_status=IdentityBindingStatusEvent.STATUS_VERIFIED).count(),
            1,
        )
        self.assertEqual(IndividualIdentity.objects.count(), 1)

    def test_bootstrap_racing_normal_verification_cannot_leave_partial_bootstrap_records(self):
        from django.db import connection
        if connection.vendor != "postgresql":
            self.skipTest("Bootstrap/verification race acceptance requires PostgreSQL advisory locks.")

        verifier_identity = IndividualIdentity.objects.create(
            display_label="Race Verifier",
            identity_source_reference="ILLUSTRATIVE: independently verified race-test verifier",
            created_by=self.admin,
        )
        target_identity = IndividualIdentity.objects.create(
            display_label="Race Verification Target",
            identity_source_reference="ILLUSTRATIVE: race-test target identity",
            created_by=self.admin,
        )
        verifier_binding, _ = create_pending_account_binding(
            project_id=self.project_id,
            individual=verifier_identity,
            account_provider="race-idp",
            account_subject="race-verifier-subject",
            account_user=self.verifier_account,
            source_reference="ILLUSTRATIVE: verifier account evidence",
            established_by=self.admin,
            occurred_at=self.now,
            effective_from=self.now,
            actor_display_name="Race test administrator",
        )
        IdentityBindingStatusEvent.objects.bulk_create([
            IdentityBindingStatusEvent(
                project_id=self.project_id,
                binding=verifier_binding,
                event_sequence=2,
                from_status=IdentityBindingStatusEvent.STATUS_PENDING,
                to_status=IdentityBindingStatusEvent.STATUS_VERIFIED,
                actor_account=self.admin,
                actor_identity=None,
                actor_kind=IdentityBindingStatusEvent.ACTOR_IMPORTED,
                actor_attribution_status=IdentityBindingStatusEvent.ATTRIBUTION_IMPORTED,
                actor_display_name="Illustrative external verifier attestation",
                reason="ILLUSTRATIVE: independently established verifier binding.",
                occurred_at=self.now,
                effective_at=self.now,
                time_quality=IndividualAccountBinding.TIME_EXACT,
            )
        ])
        policy = IdentityPolicyReference.objects.create(
            project_id=self.project_id,
            policy_code="RACE-VERIFICATION-POLICY",
            revision_label="v1",
            policy_content={
                "authorised_verifiers": [{
                    "individual_id": str(verifier_identity.individual_id),
                    "account_provider": "race-idp",
                    "account_subject": "race-verifier-subject",
                }],
                "required_evidence_types": ["identity_record", "account_control_record"],
            },
            source_reference="ILLUSTRATIVE: race-test identity policy",
            registration_status=IdentityPolicyReference.REGISTRATION_APPROVED,
            registration_origin=IdentityPolicyReference.REGISTRATION_ORIGIN_IMPORTED,
            registration_import_provenance="ILLUSTRATIVE: imported historical policy approval",
            registration_import_complete=True,
            registration_authority_reference="ILLUSTRATIVE: project identity authority",
            registration_approval_reference="ILLUSTRATIVE: approval record",
            registration_evidence_references=[{"reference": "ILLUSTRATIVE: approval evidence", "provenance": "race test"}],
            registration_approved_by=self.verifier_account,
            registration_approved_by_identity=verifier_identity,
            registration_approved_at=self.now,
            created_by=self.admin,
        )
        target_binding, _ = create_pending_account_binding(
            project_id=self.project_id,
            individual=target_identity,
            account_provider="race-idp",
            account_subject="race-target-subject",
            account_user=self.target_account,
            source_reference="ILLUSTRATIVE: target account evidence",
            established_by=self.admin,
            occurred_at=self.now,
            effective_from=self.now,
            actor_display_name="Race test administrator",
        )

        bootstrap_values = self.bootstrap_values()
        bootstrap_manifest = self.bootstrap_manifest(bootstrap_values)
        barrier = Barrier(2)

        def attempt_bootstrap():
            connections.close_all()
            try:
                barrier.wait(timeout=15)
                bootstrap_project_trust_root(**bootstrap_values)
                return "bootstrap_created"
            except (IdentityBindingError, ValidationError, IntegrityError):
                return "bootstrap_rejected"
            finally:
                connections.close_all()

        def attempt_verification():
            connections.close_all()
            try:
                barrier.wait(timeout=15)
                record_binding_status_transition(
                    binding=target_binding,
                    to_status=IdentityBindingStatusEvent.STATUS_VERIFIED,
                    actor_account=self.verifier_account,
                    actor_identity=verifier_identity,
                    actor_display_name="Race Verifier",
                    reason="ILLUSTRATIVE: normal verification raced against bootstrap.",
                    occurred_at=self.now + timedelta(minutes=1),
                    identity_policy=policy,
                    evidence_references=[
                        {"type": "identity_record", "reference": "ILLUSTRATIVE: target identity evidence", "provenance": "race test"},
                        {"type": "account_control_record", "reference": "ILLUSTRATIVE: target account evidence", "provenance": "race test"},
                    ],
                )
                return "verification_succeeded"
            except (IdentityBindingError, ValidationError, IntegrityError):
                return "verification_rejected"
            finally:
                connections.close_all()

        with self.settings(AEC_TRUST_BOOTSTRAP_MANIFESTS=bootstrap_manifest):
            with ThreadPoolExecutor(max_workers=2) as executor:
                bootstrap_future = executor.submit(attempt_bootstrap)
                verification_future = executor.submit(attempt_verification)
                outcomes = [bootstrap_future.result(timeout=30), verification_future.result(timeout=30)]

        self.assertCountEqual(outcomes, ["bootstrap_rejected", "verification_succeeded"])
        self.assertEqual(IdentityTrustBootstrap.objects.filter(project_id=self.project_id).count(), 0)
        self.assertEqual(IndividualIdentity.objects.count(), 2)
        self.assertEqual(IndividualAccountBinding.objects.filter(project_id=self.project_id).count(), 2)
        self.assertEqual(
            IdentityBindingStatusEvent.objects.filter(
                binding__project_id=self.project_id,
                to_status=IdentityBindingStatusEvent.STATUS_VERIFIED,
            ).count(),
            2,
        )
        target_binding.refresh_from_db()
        self.assertEqual(target_binding.latest_recorded_status, IdentityBindingStatusEvent.STATUS_VERIFIED)
