import uuid
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from apps.history.identity import IndividualIdentity
from apps.history.membership import (
    ProjectMembership,
    ProjectMembershipEvent,
    RoleOccupancy,
    RoleOccupancyEvent,
    reconstruct_project_membership,
    reconstruct_role_occupancy,
    record_project_membership_transition,
    record_role_occupancy_transition,
    start_project_membership,
    start_role_occupancy,
)


class MembershipAndRoleHistoryTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="membership-reviewer")
        self.project_id = uuid.uuid4()
        self.organisation_id = uuid.uuid4()
        self.now = timezone.now()
        self.individual = IndividualIdentity.objects.create(
            display_label="ILLUSTRATIVE: Individual A",
            identity_source_reference="ILLUSTRATIVE: identity evidence record A",
            created_by=self.user,
        )

    def start_membership(self, **overrides):
        values = {
            "project_id": self.project_id,
            "individual": self.individual,
            "created_by": self.user,
            "organisation_id": self.organisation_id,
            "membership_reference": "ILLUSTRATIVE: APPT-001",
            "source_reference": "ILLUSTRATIVE: project appointment APPT-001",
            "actor": self.user,
            "actor_display_name": "Membership Registrar",
            "occurred_at": self.now,
            "effective_at": self.now,
            "reason": "Membership commenced",
        }
        values.update(overrides)
        return start_project_membership(**values)

    def start_role(self, **overrides):
        values = {
            "project_id": self.project_id,
            "individual": self.individual,
            "role_code": "SITE_ENGINEER",
            "role_label": "Site Engineer",
            "created_by": self.user,
            "source_reference": "ILLUSTRATIVE: role appointment instrument RA-001",
            "actor": self.user,
            "actor_display_name": "Appointment Registrar",
            "occurred_at": self.now,
            "effective_at": self.now,
            "organisation_id": self.organisation_id,
        }
        values.update(overrides)
        return start_role_occupancy(**values)

    def test_membership_identity_and_lifecycle_events_are_immutable(self):
        membership, commenced = self.start_membership()
        self.assertEqual(commenced.event_sequence, 1)
        self.assertEqual(commenced.to_status, ProjectMembershipEvent.STATUS_ACTIVE)

        membership.source_reference = "Silently rewritten source"
        with self.assertRaises(ValidationError):
            membership.save()
        with self.assertRaises(ValidationError):
            membership.delete()

        commenced.reason = "Silently rewritten event"
        with self.assertRaises(ValidationError):
            commenced.save()
        with self.assertRaises(ValidationError):
            commenced.delete()

    def test_membership_lifecycle_uses_append_only_sequenced_transitions(self):
        membership, first = self.start_membership()
        suspended = record_project_membership_transition(
            membership=membership,
            to_status=ProjectMembershipEvent.STATUS_SUSPENDED,
            actor=self.user,
            actor_display_name="Project Administrator",
            occurred_at=self.now + timedelta(days=2),
            effective_at=self.now + timedelta(days=2),
            reason="ILLUSTRATIVE: appointment temporarily suspended",
        )
        reinstated = record_project_membership_transition(
            membership=membership,
            to_status=ProjectMembershipEvent.STATUS_ACTIVE,
            actor=self.user,
            actor_display_name="Project Administrator",
            occurred_at=self.now + timedelta(days=5),
            effective_at=self.now + timedelta(days=5),
            reason="ILLUSTRATIVE: appointment reinstated",
        )
        self.assertEqual([first.event_sequence, suspended.event_sequence, reinstated.event_sequence], [1, 2, 3])
        self.assertEqual(
            [first.to_status, suspended.to_status, reinstated.to_status],
            ["active", "suspended", "active"],
        )
        self.assertEqual(suspended.from_status, "active")
        self.assertEqual(reinstated.from_status, "suspended")

    def test_membership_rejects_invalid_or_terminal_transition(self):
        membership, _ = self.start_membership()
        with self.assertRaises(ValidationError):
            record_project_membership_transition(
                membership=membership,
                to_status=ProjectMembershipEvent.STATUS_ACTIVE,
                actor=self.user,
                actor_display_name="Registrar",
                occurred_at=self.now + timedelta(days=1),
                effective_at=self.now + timedelta(days=1),
                reason="Invalid repeated active state",
            )
        ended = record_project_membership_transition(
            membership=membership,
            to_status=ProjectMembershipEvent.STATUS_ENDED,
            actor=self.user,
            actor_display_name="Registrar",
            occurred_at=self.now + timedelta(days=2),
            effective_at=self.now + timedelta(days=2),
            reason="ILLUSTRATIVE: project appointment ended",
        )
        with self.assertRaises(ValidationError):
            record_project_membership_transition(
                membership=membership,
                to_status=ProjectMembershipEvent.STATUS_ACTIVE,
                actor=self.user,
                actor_display_name="Registrar",
                occurred_at=self.now + timedelta(days=3),
                effective_at=self.now + timedelta(days=3),
                reason="Attempt to reinstate a terminal membership",
            )
        self.assertEqual(ended.to_status, ProjectMembershipEvent.STATUS_ENDED)

    def test_membership_event_rejects_cross_project_parent(self):
        membership, _ = self.start_membership()
        invalid = ProjectMembershipEvent(
            membership=membership,
            project_id=uuid.uuid4(),
            event_type=ProjectMembershipEvent.EVENT_SUSPENDED,
            from_status=ProjectMembershipEvent.STATUS_ACTIVE,
            to_status=ProjectMembershipEvent.STATUS_SUSPENDED,
            actor=self.user,
            actor_kind="individual",
            actor_display_name="Registrar",
            occurred_at=self.now + timedelta(days=1),
            effective_at=self.now + timedelta(days=1),
            time_quality="exact",
            reason="Cross-project event",
        )
        with self.assertRaises(ValidationError):
            invalid.save()

    def test_role_occupancy_can_exist_without_membership_prerequisite(self):
        role, appointed = self.start_role(membership=None)
        self.assertIsNone(role.membership_id)
        self.assertEqual(appointed.to_status, RoleOccupancyEvent.STATUS_ACTIVE)
        self.assertEqual(role.role_code, "SITE_ENGINEER")

    def test_role_occupancy_validates_optional_membership_project_and_individual(self):
        membership, _ = self.start_membership()
        role, _ = self.start_role(membership=membership)
        self.assertEqual(role.membership_id, membership.membership_id)

        other_individual = IndividualIdentity.objects.create(
            display_label="ILLUSTRATIVE: Individual B",
            identity_source_reference="ILLUSTRATIVE: identity evidence record B",
            created_by=self.user,
        )
        invalid = RoleOccupancy(
            project_id=self.project_id,
            individual=other_individual,
            role_code="CONSULTANT",
            role_label="Consultant Engineer",
            membership=membership,
            source_reference="ILLUSTRATIVE: mismatched appointment",
            created_by=self.user,
        )
        with self.assertRaises(ValidationError):
            invalid.save()

        cross_project = RoleOccupancy(
            project_id=uuid.uuid4(),
            individual=self.individual,
            role_code="CONSULTANT",
            role_label="Consultant Engineer",
            membership=membership,
            source_reference="ILLUSTRATIVE: cross-project appointment",
            created_by=self.user,
        )
        with self.assertRaises(ValidationError):
            cross_project.save()

    def test_role_lifecycle_is_sequenced_and_immutable(self):
        role, appointed = self.start_role()
        suspended = record_role_occupancy_transition(
            role_occupancy=role,
            to_status=RoleOccupancyEvent.STATUS_SUSPENDED,
            actor=self.user,
            actor_display_name="Organisation Registrar",
            occurred_at=self.now + timedelta(days=1),
            effective_at=self.now + timedelta(days=1),
            reason="ILLUSTRATIVE: role appointment suspended",
        )
        ended = record_role_occupancy_transition(
            role_occupancy=role,
            to_status=RoleOccupancyEvent.STATUS_ENDED,
            actor=self.user,
            actor_display_name="Organisation Registrar",
            occurred_at=self.now + timedelta(days=4),
            effective_at=self.now + timedelta(days=4),
            reason="ILLUSTRATIVE: role appointment ended",
        )
        self.assertEqual([appointed.event_sequence, suspended.event_sequence, ended.event_sequence], [1, 2, 3])
        self.assertEqual(ended.from_status, RoleOccupancyEvent.STATUS_SUSPENDED)
        with self.assertRaises(ValidationError):
            ended.save()
        role.role_label = "Silently changed role title"
        with self.assertRaises(ValidationError):
            role.save()
        with self.assertRaises(ValidationError):
            role.delete()
        with self.assertRaises(ValidationError):
            record_role_occupancy_transition(
                role_occupancy=role,
                to_status=RoleOccupancyEvent.STATUS_ACTIVE,
                actor=self.user,
                actor_display_name="Organisation Registrar",
                occurred_at=self.now + timedelta(days=5),
                effective_at=self.now + timedelta(days=5),
                reason="Attempt to reopen a terminal role appointment",
            )


    def test_role_reconstruction_distinguishes_late_recorded_lifecycle_event(self):
        occurred_start = self.now - timedelta(days=10)
        role, appointed = self.start_role(
            occurred_at=occurred_start,
            effective_at=occurred_start,
        )
        query_time = self.now - timedelta(days=2)
        RoleOccupancyEvent.objects.filter(pk=appointed.pk).update(
            recorded_at=query_time - timedelta(days=2)
        )
        late_suspension_time = query_time - timedelta(days=1)
        suspended = record_role_occupancy_transition(
            role_occupancy=role,
            to_status=RoleOccupancyEvent.STATUS_SUSPENDED,
            actor=self.user,
            actor_display_name="Imported appointment registrar",
            actor_kind="imported",
            occurred_at=late_suspension_time,
            effective_at=late_suspension_time,
            reason="ILLUSTRATIVE: back-entered role suspension",
            source_reference="ILLUSTRATIVE: dated role appointment register",
        )
        self.assertGreater(suspended.recorded_at, query_time)

        known = reconstruct_role_occupancy(role, query_time, "as_known_then")
        understood = reconstruct_role_occupancy(role, query_time, "as_now_understood")
        self.assertEqual(known["status"], RoleOccupancyEvent.STATUS_ACTIVE)
        self.assertEqual(understood["status"], RoleOccupancyEvent.STATUS_SUSPENDED)
        self.assertTrue(understood["events"][-1]["recorded_after_query_time"])

    def test_role_event_rejects_cross_project_scope(self):
        role, _ = self.start_role()
        invalid = RoleOccupancyEvent(
            role_occupancy=role,
            project_id=uuid.uuid4(),
            event_type=RoleOccupancyEvent.EVENT_SUSPENDED,
            from_status=RoleOccupancyEvent.STATUS_ACTIVE,
            to_status=RoleOccupancyEvent.STATUS_SUSPENDED,
            actor=self.user,
            actor_kind="individual",
            actor_display_name="Registrar",
            occurred_at=self.now + timedelta(days=1),
            effective_at=self.now + timedelta(days=1),
            time_quality="exact",
            reason="Cross-project role event",
        )
        with self.assertRaises(ValidationError):
            invalid.save()

    def test_as_known_then_and_as_now_understood_distinguish_late_recorded_membership_event(self):
        occurred_start = self.now - timedelta(days=10)
        membership, commenced = self.start_membership(
            occurred_at=occurred_start,
            effective_at=occurred_start,
        )
        query_time = self.now - timedelta(days=2)
        # The initial event was recorded before the query time.
        ProjectMembershipEvent.objects.filter(pk=commenced.pk).update(
            recorded_at=query_time - timedelta(days=2)
        )
        late_suspension_time = query_time - timedelta(days=1)
        suspended = record_project_membership_transition(
            membership=membership,
            to_status=ProjectMembershipEvent.STATUS_SUSPENDED,
            actor=self.user,
            actor_display_name="Imported project registrar",
            actor_kind="imported",
            occurred_at=late_suspension_time,
            effective_at=late_suspension_time,
            reason="ILLUSTRATIVE: back-entered suspension event",
            source_reference="ILLUSTRATIVE: dated appointment register",
        )
        self.assertGreater(suspended.recorded_at, query_time)

        known = reconstruct_project_membership(membership, query_time, "as_known_then")
        understood = reconstruct_project_membership(membership, query_time, "as_now_understood")
        self.assertEqual(known["status"], ProjectMembershipEvent.STATUS_ACTIVE)
        self.assertEqual(understood["status"], ProjectMembershipEvent.STATUS_SUSPENDED)
        self.assertFalse(known["events"][-1]["recorded_after_query_time"])
        self.assertTrue(understood["events"][-1]["recorded_after_query_time"])

    def test_unknown_event_time_is_not_inferred_and_marks_history_incomplete(self):
        membership, _ = self.start_membership(
            occurred_at=None,
            effective_at=None,
            time_quality="unknown",
            reason="ILLUSTRATIVE: imported membership with unknown date",
            actor_kind="imported",
            actor=None,
            actor_display_name="Imported source record",
        )
        result = reconstruct_project_membership(
            membership,
            self.now + timedelta(days=1),
            "as_now_understood",
        )
        self.assertEqual(result["status"], "unknown")
        self.assertEqual(result["coverage"], "incomplete")
        self.assertEqual(result["unresolved_event_count"], 1)
        self.assertIsNone(result["unresolved_events"][0]["occurred_at"])

    def test_future_effective_membership_event_is_not_applied_early(self):
        future = self.now + timedelta(days=5)
        membership, _ = self.start_membership(effective_at=future)
        result = reconstruct_project_membership(
            membership,
            self.now + timedelta(days=1),
            "as_known_then",
        )
        self.assertEqual(result["status"], "not_yet_effective")
        self.assertEqual(result["coverage"], "complete")

    def test_event_recorded_before_query_but_occurring_after_query_is_not_applied(self):
        membership, _ = self.start_membership(
            occurred_at=self.now + timedelta(days=2),
            effective_at=self.now - timedelta(days=2),
        )
        result = reconstruct_project_membership(
            membership,
            self.now + timedelta(seconds=1),
            "as_known_then",
        )
        self.assertEqual(result["event_count"], 1)
        self.assertEqual(result["status"], "not_yet_effective")
        self.assertEqual(result["coverage"], "complete")

    def test_imported_role_event_preserves_source_time_context_and_actor_kind(self):
        role, event = self.start_role(
            actor=None,
            actor_kind="imported",
            actor_display_name="Imported appointment register",
            source_time_context={"source_precision": "date_only", "source_timezone": "Africa/Lagos"},
        )
        self.assertEqual(event.actor_kind, "imported")
        self.assertEqual(event.source_time_context["source_precision"], "date_only")
        self.assertEqual(event.source_time_context["source_timezone"], "Africa/Lagos")

    def test_start_service_rolls_back_membership_if_initial_event_is_invalid(self):
        before = ProjectMembership.objects.count()
        with self.assertRaises(ValidationError):
            self.start_membership(actor_display_name="")
        self.assertEqual(ProjectMembership.objects.count(), before)

    def test_reconstruction_requires_offset_aware_query_time_and_explicit_view(self):
        membership, _ = self.start_membership()
        with self.assertRaises(ValueError):
            reconstruct_project_membership(membership, self.now.replace(tzinfo=None), "as_known_then")
        with self.assertRaises(ValueError):
            reconstruct_project_membership(membership, self.now, "latest")
