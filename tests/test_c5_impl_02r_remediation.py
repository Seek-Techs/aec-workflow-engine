import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import DatabaseError, connection, transaction, close_old_connections
from django.test import TestCase, TransactionTestCase
from django.utils import timezone

from apps.history.identity import IndividualIdentity
from apps.history.membership import (
    ProjectMembership,
    ProjectMembershipEvent,
    ProjectMembershipSupersession,
    RoleOccupancy,
    RoleOccupancyEvent,
    RoleOccupancySupersession,
    record_project_membership_transition,
    record_role_occupancy_transition,
    reconstruct_project_membership,
    reconstruct_role_occupancy,
    start_project_membership,
    start_role_occupancy,
)
from apps.history.models import HistoricalEventMixin


class C5Impl02RemediationTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="c5r-reviewer")
        self.project_id = uuid.uuid4()
        self.now = timezone.now()
        self.individual = IndividualIdentity.objects.create(
            display_label="ILLUSTRATIVE: C5R Individual",
            identity_source_reference="ILLUSTRATIVE: C5R identity source",
            created_by=self.user,
        )

    def membership(self, **kwargs):
        values = {
            "project_id": self.project_id,
            "individual": self.individual,
            "created_by": self.user,
            "source_reference": "ILLUSTRATIVE: membership appointment instrument",
            "actor": self.user,
            "actor_display_name": "Membership Registrar",
            "occurred_at": self.now,
            "effective_at": self.now,
        }
        values.update(kwargs)
        return start_project_membership(**values)

    def role(self, **kwargs):
        values = {
            "project_id": self.project_id,
            "individual": self.individual,
            "role_code": "SITE_ENGINEER",
            "role_label": "Site Engineer",
            "created_by": self.user,
            "source_reference": "ILLUSTRATIVE: role appointment instrument",
            "actor": self.user,
            "actor_display_name": "Role Registrar",
            "occurred_at": self.now,
            "effective_at": self.now,
        }
        values.update(kwargs)
        return start_role_occupancy(**values)

    def test_date_only_occurrence_is_an_interval_not_an_exact_instant(self):
        lower = self.now - timedelta(days=4)
        upper = self.now - timedelta(days=3)
        membership, event = self.membership(
            occurred_at=None,
            time_quality=HistoricalEventMixin.TIME_DATE_ONLY,
            effective_at=lower,
            source_time_context={
                "occurred_at_bounds": {
                    "lower": lower.isoformat(),
                    "upper": upper.isoformat(),
                    "lower_inclusive": True,
                    "upper_inclusive": True,
                    "source_precision": "date_only",
                    "source_timezone": "Africa/Lagos",
                }
            },
        )
        self.assertIsNone(event.occurred_at)
        before = reconstruct_project_membership(membership, lower - timedelta(seconds=1), "as_now_understood")
        within = reconstruct_project_membership(membership, lower + timedelta(hours=12), "as_now_understood")
        after = reconstruct_project_membership(membership, upper + timedelta(seconds=1), "as_now_understood")
        self.assertEqual(before["status"], "unknown")
        self.assertEqual(within["coverage"], "incomplete")
        self.assertEqual(within["status"], "unknown")
        self.assertEqual(after["status"], "active")
        self.assertEqual(after["coverage"], "complete")

    def test_approximate_effective_time_is_not_promoted_to_an_instant(self):
        lower = self.now + timedelta(days=1)
        upper = self.now + timedelta(days=3)
        membership, event = self.membership(
            effective_at=None,
            effective_time_quality=HistoricalEventMixin.TIME_APPROXIMATE,
            source_time_context={
                "effective_at_bounds": {
                    "lower": lower.isoformat(),
                    "upper": upper.isoformat(),
                    "lower_inclusive": True,
                    "upper_inclusive": True,
                }
            },
        )
        self.assertIsNone(event.effective_at)
        within = reconstruct_project_membership(membership, lower + timedelta(hours=1), "as_known_then")
        after = reconstruct_project_membership(membership, upper + timedelta(seconds=1), "as_known_then")
        self.assertEqual(within["coverage"], "incomplete")
        self.assertEqual(within["status"], "unknown")
        self.assertEqual(after["status"], "active")

    def test_account_only_actor_is_not_inferred_as_a_human_identity(self):
        membership, _ = self.membership()
        event = record_project_membership_transition(
            membership=membership,
            to_status=ProjectMembershipEvent.STATUS_SUSPENDED,
            actor=self.user,
            actor_display_name="Mutable username snapshot",
            occurred_at=self.now + timedelta(hours=1),
            effective_at=self.now + timedelta(hours=1),
            reason="ILLUSTRATIVE: suspension",
        )
        result = reconstruct_project_membership(
            membership, self.now + timedelta(days=1), "as_known_then"
        )
        self.assertIsNone(event.actor_identity_id)
        self.assertIsNone(event.actor_account_binding_id)
        self.assertEqual(result["events"][-1]["actor_attribution_status"], "account_only_unverified")
        with self.assertRaises(ValidationError):
            record_project_membership_transition(
                membership=membership,
                to_status=ProjectMembershipEvent.STATUS_ENDED,
                actor=self.user,
                actor_display_name="Claimed person without binding",
                actor_identity=self.individual,
                actor_attribution_status="verified_individual",
                occurred_at=self.now + timedelta(days=2),
                effective_at=self.now + timedelta(days=2),
                reason="Unsupported identity assertion",
            )

    def test_lifecycle_source_is_not_silently_inherited(self):
        membership, _ = self.membership()
        event = record_project_membership_transition(
            membership=membership,
            to_status=ProjectMembershipEvent.STATUS_SUSPENDED,
            actor=self.user,
            actor_display_name="Registrar",
            occurred_at=self.now + timedelta(hours=1),
            effective_at=self.now + timedelta(hours=1),
            reason="ILLUSTRATIVE: suspension with no source supplied",
        )
        self.assertEqual(event.source_reference, "")
        self.assertEqual(event.event_data["provenance_status"], "missing")
        reused = record_project_membership_transition(
            membership=membership,
            to_status=ProjectMembershipEvent.STATUS_ACTIVE,
            actor=self.user,
            actor_display_name="Registrar",
            occurred_at=self.now + timedelta(hours=2),
            effective_at=self.now + timedelta(hours=2),
            reason="ILLUSTRATIVE: reinstatement",
            source_reuse_declaration="ILLUSTRATIVE: same appointment instrument expressly relied upon for reinstatement",
        )
        self.assertEqual(reused.source_reference, "")
        self.assertEqual(reused.event_data["provenance_status"], "explicit_source_reuse")

    def test_membership_supersession_requires_explicit_replacement(self):
        predecessor, _ = self.membership()
        successor, _ = self.membership(
            membership_reference="ILLUSTRATIVE: replacement membership",
            source_reference="ILLUSTRATIVE: replacement appointment instrument",
        )
        relation = ProjectMembershipSupersession.objects.create(
            project_id=self.project_id,
            predecessor=predecessor,
            successor=successor,
            reason="ILLUSTRATIVE: replacement appointment",
            source_reference="ILLUSTRATIVE: replacement instrument",
            actor=self.user,
            occurred_at=self.now + timedelta(days=1),
        )
        event = record_project_membership_transition(
            membership=predecessor,
            to_status=ProjectMembershipEvent.STATUS_SUPERSEDED,
            actor=self.user,
            actor_display_name="Registrar",
            occurred_at=self.now + timedelta(days=1),
            effective_at=self.now + timedelta(days=1),
            reason="ILLUSTRATIVE: superseded by replacement",
            source_reference="ILLUSTRATIVE: replacement instrument",
            supersession=relation,
        )
        self.assertEqual(event.supersession_id, relation.supersession_id)
        self.assertEqual(relation.successor_id, successor.membership_id)
        with self.assertRaises(ValidationError):
            ProjectMembershipSupersession.objects.create(
                project_id=self.project_id,
                predecessor=successor,
                successor=predecessor,
                reason="ILLUSTRATIVE: cycle",
                source_reference="ILLUSTRATIVE: cycle source",
                actor=self.user,
                occurred_at=self.now + timedelta(days=2),
            )

    def test_role_supersession_is_explicit_and_same_individual(self):
        predecessor, _ = self.role()
        successor, _ = self.role(
            role_code="SENIOR_SITE_ENGINEER",
            role_label="Senior Site Engineer",
            source_reference="ILLUSTRATIVE: revised role appointment",
        )
        relation = RoleOccupancySupersession.objects.create(
            project_id=self.project_id,
            predecessor=predecessor,
            successor=successor,
            reason="ILLUSTRATIVE: role replacement",
            source_reference="ILLUSTRATIVE: revised appointment",
            actor=self.user,
            occurred_at=self.now + timedelta(days=1),
        )
        event = record_role_occupancy_transition(
            role_occupancy=predecessor,
            to_status=RoleOccupancyEvent.STATUS_SUPERSEDED,
            actor=self.user,
            actor_display_name="Registrar",
            occurred_at=self.now + timedelta(days=1),
            effective_at=self.now + timedelta(days=1),
            reason="ILLUSTRATIVE: superseded",
            source_reference="ILLUSTRATIVE: revised appointment",
            supersession=relation,
        )
        self.assertEqual(event.supersession_id, relation.supersession_id)
        self.assertEqual(reconstruct_role_occupancy(predecessor, self.now + timedelta(days=2), "as_known_then")["status"], "superseded")

    def test_postgresql_trigger_rejects_cross_project_role_membership_link(self):
        membership, _ = self.membership(project_id=uuid.uuid4())
        role, _ = self.role()
        with self.assertRaises(DatabaseError):
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute(
                        "UPDATE history_roleoccupancy SET membership_id = %s WHERE role_occupancy_id = %s",
                        [str(membership.membership_id), str(role.role_occupancy_id)],
                    )

    def test_postgresql_trigger_rejects_cross_project_lifecycle_event(self):
        membership, event = self.membership()
        with self.assertRaises(DatabaseError):
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute(
                        "UPDATE history_projectmembershipevent SET project_id = %s WHERE event_id = %s",
                        [str(uuid.uuid4()), str(event.event_id)],
                    )

    def test_postgresql_trigger_rejects_cross_project_supersession(self):
        predecessor, _ = self.membership()
        successor, _ = self.membership(
            membership_reference="ILLUSTRATIVE: successor",
            source_reference="ILLUSTRATIVE: successor instrument",
        )
        with self.assertRaises(DatabaseError):
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute(
                        """INSERT INTO history_projectmembershipsupersession
                        (supersession_id, project_id, reason, source_reference, source_reuse_declaration,
                         occurred_at, recorded_at, time_quality, actor_id, actor_identity_id,
                         actor_account_binding_id, actor_attribution_status, source_time_context,
                         predecessor_id, successor_id)
                        VALUES (%s, %s, %s, %s, %s, %s, NOW(), %s, %s, NULL, NULL, %s, '{}'::jsonb, %s, %s)""",
                        [str(uuid.uuid4()), str(uuid.uuid4()), "cross-project", "source", "", self.now,
                         "exact", self.user.pk, "account_only_unverified",
                         str(predecessor.membership_id), str(successor.membership_id)],
                    )


class C5Impl02RemediationConcurrencyTests(TransactionTestCase):
    reset_sequences = True

    def setUp(self):
        self.user = get_user_model().objects.create_user(username="c5r-concurrent-reviewer")
        self.project_id = uuid.uuid4()
        self.now = timezone.now()
        self.individual = IndividualIdentity.objects.create(
            display_label="ILLUSTRATIVE: Concurrent Individual",
            identity_source_reference="ILLUSTRATIVE: concurrent identity source",
            created_by=self.user,
        )
        self.membership, _ = start_project_membership(
            project_id=self.project_id,
            individual=self.individual,
            created_by=self.user,
            source_reference="ILLUSTRATIVE: concurrent appointment",
            actor=self.user,
            actor_display_name="Concurrent registrar",
            occurred_at=self.now,
            effective_at=self.now,
        )

    def test_concurrent_lifecycle_transitions_are_serialised_and_sequences_remain_unique(self):
        barrier = Barrier(2)

        def transition(target):
            close_old_connections()
            try:
                barrier.wait(timeout=10)
                return record_project_membership_transition(
                    membership=self.membership,
                    to_status=target,
                    actor=self.user,
                    actor_display_name="Concurrent registrar",
                    occurred_at=self.now + timedelta(minutes=1),
                    effective_at=self.now + timedelta(minutes=1),
                    reason="ILLUSTRATIVE: concurrent transition",
                    source_reference="ILLUSTRATIVE: concurrent transition record",
                ).event_sequence
            except ValidationError:
                return "rejected_stale_transition"
            finally:
                close_old_connections()

        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes = list(pool.map(transition, [
                ProjectMembershipEvent.STATUS_SUSPENDED,
                ProjectMembershipEvent.STATUS_ENDED,
            ]))
        events = list(ProjectMembershipEvent.objects.filter(membership=self.membership).order_by("event_sequence"))
        sequences = [event.event_sequence for event in events]
        self.assertEqual(sequences, list(range(1, len(sequences) + 1)))
        self.assertEqual(len(sequences), len(set(sequences)))
        self.assertIn(len(outcomes), [2])
        self.assertGreaterEqual(len(events), 2)
        self.assertIn(events[-1].to_status, {
            ProjectMembershipEvent.STATUS_SUSPENDED,
            ProjectMembershipEvent.STATUS_ENDED,
        })
