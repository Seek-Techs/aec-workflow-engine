import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import DatabaseError, connection, connections, transaction, close_old_connections
from django.test import TestCase, TransactionTestCase
from django.utils import timezone

from apps.history.identity import IndividualAccountBinding, IdentityBindingStatusEvent, IndividualIdentity
from apps.history.identity_services import create_pending_account_binding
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
                "source_representation": "ILLUSTRATIVE: original source date/time wording",
                "source_timezone": "Africa/Lagos",
                "occurred_at_bounds": {
                    "lower": lower.isoformat(),
                    "upper": upper.isoformat(),
                    "lower_inclusive": True,
                    "upper_inclusive": True,
                    "source_precision": "date_only",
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
                "source_representation": "ILLUSTRATIVE: approximate effective date wording",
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

    def test_verified_actor_binding_is_checked_at_event_time_and_snapshot_survives_later_revocation(self):
        binding, _ = create_pending_account_binding(
            project_id=self.project_id,
            individual=self.individual,
            account_provider="local-test",
            account_subject="verified-actor-subject-001",
            account_user=self.user,
            source_reference="ILLUSTRATIVE: verified actor binding source",
            established_by=self.user,
            occurred_at=self.now,
            effective_from=self.now,
            actor_display_name="Identity Registrar",
        )
        IdentityBindingStatusEvent.objects.bulk_create([
            IdentityBindingStatusEvent(
                project_id=self.project_id,
                binding=binding,
                event_sequence=2,
                from_status=IdentityBindingStatusEvent.STATUS_PENDING,
                to_status=IdentityBindingStatusEvent.STATUS_VERIFIED,
                actor_account=self.user,
                actor_identity=None,
                actor_kind=IdentityBindingStatusEvent.ACTOR_IMPORTED,
                actor_attribution_status=IdentityBindingStatusEvent.ATTRIBUTION_IMPORTED,
                actor_display_name="External trust bootstrap",
                reason="ILLUSTRATIVE: verified binding evidence imported",
                occurred_at=self.now + timedelta(minutes=1),
                effective_at=self.now + timedelta(minutes=1),
                time_quality=IndividualAccountBinding.TIME_EXACT,
            )
        ])
        membership, _ = self.membership()
        event_time = self.now + timedelta(minutes=2)
        event = record_project_membership_transition(
            membership=membership,
            to_status=ProjectMembershipEvent.STATUS_SUSPENDED,
            actor=self.user,
            actor_display_name="Verified actor snapshot",
            actor_identity=self.individual,
            actor_account_binding=binding,
            actor_attribution_status="verified_individual",
            occurred_at=event_time,
            effective_at=event_time,
            reason="ILLUSTRATIVE: verified actor transition",
            source_reference="ILLUSTRATIVE: verified actor event source",
        )
        IdentityBindingStatusEvent.objects.bulk_create([
            IdentityBindingStatusEvent(
                project_id=self.project_id,
                binding=binding,
                event_sequence=3,
                from_status=IdentityBindingStatusEvent.STATUS_VERIFIED,
                to_status=IdentityBindingStatusEvent.STATUS_REVOKED,
                actor_account=self.user,
                actor_identity=None,
                actor_kind=IdentityBindingStatusEvent.ACTOR_IMPORTED,
                actor_attribution_status=IdentityBindingStatusEvent.ATTRIBUTION_IMPORTED,
                actor_display_name="External revocation record",
                reason="ILLUSTRATIVE: later account-binding revocation",
                occurred_at=self.now + timedelta(days=1),
                effective_at=self.now + timedelta(days=1),
                time_quality=IndividualAccountBinding.TIME_EXACT,
            )
        ])
        result = reconstruct_project_membership(
            membership, self.now + timedelta(days=2), "as_known_then"
        )
        self.assertEqual(event.actor_attribution_status, "verified_individual")
        self.assertEqual(event.actor_identity_id, self.individual.individual_id)
        self.assertEqual(event.actor_account_binding_id, binding.binding_id)
        self.assertEqual(result["events"][-1]["actor_attribution_status"], "verified_individual")
        self.assertEqual(result["events"][-1]["actor_identity_id"], str(self.individual.individual_id))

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

    def test_membership_supersession_supports_a_linear_replacement_chain(self):
        first, _ = self.membership()
        second, _ = self.membership(
            membership_reference="ILLUSTRATIVE: second membership",
            source_reference="ILLUSTRATIVE: second appointment source",
        )
        third, _ = self.membership(
            membership_reference="ILLUSTRATIVE: third membership",
            source_reference="ILLUSTRATIVE: third appointment source",
        )
        first_link = ProjectMembershipSupersession.objects.create(
            project_id=self.project_id,
            predecessor=first,
            successor=second,
            reason="ILLUSTRATIVE: first replacement",
            source_reference="ILLUSTRATIVE: first replacement source",
            actor=self.user,
            occurred_at=self.now + timedelta(days=1),
        )
        second_link = ProjectMembershipSupersession.objects.create(
            project_id=self.project_id,
            predecessor=second,
            successor=third,
            reason="ILLUSTRATIVE: second replacement",
            source_reference="ILLUSTRATIVE: second replacement source",
            actor=self.user,
            occurred_at=self.now + timedelta(days=2),
        )
        first_event = record_project_membership_transition(
            membership=first,
            to_status=ProjectMembershipEvent.STATUS_SUPERSEDED,
            actor=self.user,
            actor_display_name="Registrar",
            occurred_at=self.now + timedelta(days=1),
            effective_at=self.now + timedelta(days=1),
            reason="ILLUSTRATIVE: first supersession",
            source_reference="ILLUSTRATIVE: first replacement source",
            supersession=first_link,
        )
        second_event = record_project_membership_transition(
            membership=second,
            to_status=ProjectMembershipEvent.STATUS_SUPERSEDED,
            actor=self.user,
            actor_display_name="Registrar",
            occurred_at=self.now + timedelta(days=2),
            effective_at=self.now + timedelta(days=2),
            reason="ILLUSTRATIVE: second supersession",
            source_reference="ILLUSTRATIVE: second replacement source",
            supersession=second_link,
        )
        self.assertEqual(first_event.supersession.successor_id, second.membership_id)
        self.assertEqual(second_event.supersession.successor_id, third.membership_id)

    def test_supersession_rejects_a_different_individual(self):
        predecessor, _ = self.membership()
        other_individual = IndividualIdentity.objects.create(
            display_label="ILLUSTRATIVE: Different Individual",
            identity_source_reference="ILLUSTRATIVE: different identity source",
            created_by=self.user,
        )
        successor, _ = self.membership(
            individual=other_individual,
            membership_reference="ILLUSTRATIVE: other person's membership",
            source_reference="ILLUSTRATIVE: other person's appointment source",
        )
        with self.assertRaises(ValidationError):
            ProjectMembershipSupersession.objects.create(
                project_id=self.project_id,
                predecessor=predecessor,
                successor=successor,
                reason="ILLUSTRATIVE: invalid cross-individual replacement",
                source_reference="ILLUSTRATIVE: invalid replacement source",
                actor=self.user,
                occurred_at=self.now + timedelta(days=1),
            )

    def test_failed_transition_rolls_back_without_consuming_event_sequence(self):
        membership, initial = self.membership()
        with self.assertRaises(ValidationError):
            record_project_membership_transition(
                membership=membership,
                to_status=ProjectMembershipEvent.STATUS_SUSPENDED,
                actor=self.user,
                actor_display_name="Registrar",
                occurred_at=self.now + timedelta(minutes=1),
                effective_at=self.now - timedelta(minutes=1),
                reason="ILLUSTRATIVE: invalid backwards effective time",
                source_reference="ILLUSTRATIVE: invalid transition source",
            )
        self.assertEqual(ProjectMembershipEvent.objects.filter(membership=membership).count(), 1)
        valid = record_project_membership_transition(
            membership=membership,
            to_status=ProjectMembershipEvent.STATUS_SUSPENDED,
            actor=self.user,
            actor_display_name="Registrar",
            occurred_at=self.now + timedelta(minutes=2),
            effective_at=self.now + timedelta(minutes=2),
            reason="ILLUSTRATIVE: valid transition after rollback",
            source_reference="ILLUSTRATIVE: valid transition source",
        )
        self.assertEqual(initial.event_sequence, 1)
        self.assertEqual(valid.event_sequence, 2)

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
        reconstructed = reconstruct_project_membership(
            predecessor, self.now + timedelta(days=2), "as_known_then"
        )
        self.assertEqual(
            reconstructed["events"][-1]["supersession_relationship"]["successor_id"],
            str(successor.membership_id),
        )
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
                        [str(uuid.uuid4()), str(self.project_id), "direct SQL cycle",
                         "ILLUSTRATIVE: cycle instrument", "", self.now + timedelta(days=2),
                         "exact", self.user.pk, "account_only_unverified",
                         str(successor.membership_id), str(predecessor.membership_id)],
                    )

    def test_superseded_status_without_established_replacement_is_rejected(self):
        membership, _ = self.membership()
        with self.assertRaises(ValidationError):
            record_project_membership_transition(
                membership=membership,
                to_status=ProjectMembershipEvent.STATUS_SUPERSEDED,
                actor=self.user,
                actor_display_name="Registrar",
                occurred_at=self.now + timedelta(days=1),
                effective_at=self.now + timedelta(days=1),
                reason="Replacement not established",
                source_reference="ILLUSTRATIVE: unsupported replacement source",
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
        reconstructed = reconstruct_role_occupancy(predecessor, self.now + timedelta(days=2), "as_known_then")
        self.assertEqual(reconstructed["status"], "superseded")
        self.assertEqual(
            reconstructed["events"][-1]["supersession_relationship"]["successor_id"],
            str(successor.role_occupancy_id),
        )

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

    def test_postgresql_triggers_protect_stable_membership_and_role_identity(self):
        membership, _ = self.membership()
        role, _ = self.role()
        with self.assertRaises(DatabaseError):
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute(
                        "UPDATE history_projectmembership SET project_id = %s WHERE membership_id = %s",
                        [str(uuid.uuid4()), str(membership.membership_id)],
                    )
        with self.assertRaises(DatabaseError):
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute(
                        "UPDATE history_roleoccupancy SET individual_id = %s WHERE role_occupancy_id = %s",
                        [str(uuid.uuid4()), str(role.role_occupancy_id)],
                    )

    def test_postgresql_trigger_rejects_unverified_actor_identity_assertion(self):
        membership, event = self.membership()
        with self.assertRaises(DatabaseError):
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute(
                        "UPDATE history_projectmembershipevent SET actor_identity_id = %s WHERE event_id = %s",
                        [str(self.individual.individual_id), str(event.event_id)],
                    )

    def test_postgresql_trigger_protects_account_binding_identity_context(self):
        binding = IndividualAccountBinding.objects.create(
            project_id=self.project_id,
            individual=self.individual,
            account_provider="github",
            account_subject="immutable-subject-for-db-guard",
            account_user=self.user,
            source_reference="ILLUSTRATIVE: binding source",
            evidence_references=[],
            established_by=self.user,
            occurred_at=self.now,
            effective_from=self.now,
        )
        with self.assertRaises(DatabaseError):
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute(
                        "UPDATE history_individualaccountbinding SET account_subject = %s WHERE binding_id = %s",
                        ["mutated-subject", str(binding.binding_id)],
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


    def test_c5r_x01_date_only_suspension_and_account_only_actor_remain_uncertain(self):
        membership, _ = self.membership(occurred_at=self.now - timedelta(days=10), effective_at=self.now - timedelta(days=10))
        lower = self.now - timedelta(days=2)
        upper = self.now + timedelta(days=2)
        record_project_membership_transition(
            membership=membership,
            to_status=ProjectMembershipEvent.STATUS_SUSPENDED,
            actor=self.user,
            actor_display_name="Account-only registrar",
            occurred_at=None,
            effective_at=self.now - timedelta(days=1),
            time_quality=HistoricalEventMixin.TIME_DATE_ONLY,
            source_time_context={
                "source_representation": "ILLUSTRATIVE: original source date/time wording",
                "source_timezone": "Africa/Lagos",
                "occurred_at_bounds": {
                    "lower": lower.isoformat(),
                    "upper": upper.isoformat(),
                    "lower_inclusive": True,
                    "upper_inclusive": True,
                    "source_precision": "date_only",
                }
            },
            reason="ILLUSTRATIVE: uncertain suspension chronology",
            source_reference="ILLUSTRATIVE: dated register",
        )
        result = reconstruct_project_membership(membership, self.now, "as_now_understood")
        self.assertEqual(result["status"], "active")
        self.assertEqual(result["coverage"], "incomplete")
        self.assertEqual(result["events"][-1]["actor_attribution_status"], "account_only_unverified")

    def test_c5r_x05_postgresql_rejects_cross_project_role_supersession(self):
        predecessor, _ = self.role()
        successor, _ = self.role(role_code="REPLACEMENT", role_label="Replacement Role")
        with self.assertRaises(DatabaseError):
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute(
                        """INSERT INTO history_roleoccupancysupersession
                        (supersession_id, project_id, reason, source_reference, source_reuse_declaration,
                         occurred_at, recorded_at, time_quality, actor_id, actor_identity_id,
                         actor_account_binding_id, actor_attribution_status, source_time_context,
                         predecessor_id, successor_id)
                        VALUES (%s, %s, %s, %s, %s, %s, NOW(), %s, %s, NULL, NULL, %s, '{}'::jsonb, %s, %s)""",
                        [str(uuid.uuid4()), str(uuid.uuid4()), "cross-project role supersession",
                         "source", "", self.now, "exact", self.user.pk, "account_only_unverified",
                         str(predecessor.role_occupancy_id), str(successor.role_occupancy_id)],
                    )

    def test_c5r_x06_disputed_account_binding_does_not_become_person_identity(self):
        binding = IndividualAccountBinding.objects.create(
            project_id=self.project_id,
            individual=self.individual,
            account_provider="github",
            account_subject="immutable-account-subject-001",
            account_user=self.user,
            source_reference="ILLUSTRATIVE: disputed account binding source",
            evidence_references=[{"reference": "ILLUSTRATIVE: evidence", "provenance": "ILLUSTRATIVE: imported"}],
            established_by=self.user,
            occurred_at=self.now,
            effective_from=self.now,
        )
        IdentityBindingStatusEvent.objects.create(
            project_id=self.project_id,
            binding=binding,
            from_status=None,
            to_status=IdentityBindingStatusEvent.STATUS_PENDING,
            actor_account=self.user,
            actor_kind=IdentityBindingStatusEvent.ACTOR_INDIVIDUAL,
            actor_attribution_status=IdentityBindingStatusEvent.ATTRIBUTION_ACCOUNT_ONLY,
            actor_display_name="Binding registrar",
            reason="ILLUSTRATIVE: binding pending",
            occurred_at=self.now,
            effective_at=self.now,
            time_quality="exact",
        )
        IdentityBindingStatusEvent.objects.create(
            project_id=self.project_id,
            binding=binding,
            from_status=IdentityBindingStatusEvent.STATUS_PENDING,
            to_status=IdentityBindingStatusEvent.STATUS_DISPUTED,
            actor_account=self.user,
            actor_kind=IdentityBindingStatusEvent.ACTOR_INDIVIDUAL,
            actor_attribution_status=IdentityBindingStatusEvent.ATTRIBUTION_ACCOUNT_ONLY,
            actor_display_name="Dispute registrar",
            reason="ILLUSTRATIVE: binding disputed",
            occurred_at=self.now + timedelta(minutes=1),
            effective_at=self.now + timedelta(minutes=1),
            time_quality="exact",
        )
        membership, _ = self.membership()
        event = record_project_membership_transition(
            membership=membership,
            to_status=ProjectMembershipEvent.STATUS_SUSPENDED,
            actor=self.user,
            actor_display_name="Account holder; identity disputed",
            actor_account_binding=binding,
            actor_attribution_status="disputed",
            occurred_at=self.now + timedelta(hours=1),
            effective_at=self.now + timedelta(hours=1),
            reason="ILLUSTRATIVE: action by disputed account holder",
            source_reference="ILLUSTRATIVE: event source",
        )
        IdentityBindingStatusEvent.objects.create(
            project_id=self.project_id,
            binding=binding,
            from_status=IdentityBindingStatusEvent.STATUS_DISPUTED,
            to_status=IdentityBindingStatusEvent.STATUS_REVOKED,
            actor_account=self.user,
            actor_kind=IdentityBindingStatusEvent.ACTOR_INDIVIDUAL,
            actor_attribution_status=IdentityBindingStatusEvent.ATTRIBUTION_ACCOUNT_ONLY,
            actor_display_name="Revocation registrar",
            reason="ILLUSTRATIVE: later binding revocation",
            occurred_at=self.now + timedelta(days=1),
            effective_at=self.now + timedelta(days=1),
            time_quality="exact",
        )
        result = reconstruct_project_membership(membership, self.now + timedelta(days=2), "as_known_then")
        self.assertEqual(event.actor_attribution_status, "disputed")
        self.assertEqual(event.actor_account_binding_id, binding.binding_id)
        self.assertIsNone(event.actor_identity_id)
        self.assertEqual(result["events"][-1]["actor_attribution_status"], "disputed")

    def test_c5r_x07_as_now_understood_includes_late_recorded_earlier_event(self):
        membership, commenced = self.membership()
        query_time = self.now + timedelta(days=2)
        ProjectMembershipEvent.objects.filter(pk=commenced.pk).update(
            recorded_at=query_time - timedelta(days=1)
        )
        late = record_project_membership_transition(
            membership=membership,
            to_status=ProjectMembershipEvent.STATUS_SUSPENDED,
            actor=self.user,
            actor_display_name="Imported registrar",
            occurred_at=self.now + timedelta(days=1),
            effective_at=self.now + timedelta(days=1),
            reason="ILLUSTRATIVE: late-recorded suspension",
            source_reference="ILLUSTRATIVE: historic register",
        )
        ProjectMembershipEvent.objects.filter(pk=late.pk).update(
            recorded_at=query_time + timedelta(days=1)
        )
        known = reconstruct_project_membership(membership, query_time, "as_known_then")
        understood = reconstruct_project_membership(membership, query_time, "as_now_understood")
        self.assertEqual(known["status"], "active")
        self.assertEqual(understood["status"], "suspended")
        self.assertTrue(understood["events"][-1]["recorded_after_query_time"])

    def test_back_entered_event_with_earlier_occurrence_does_not_rewrite_sequence_state(self):
        membership, _ = self.membership()
        record_project_membership_transition(
            membership=membership,
            to_status=ProjectMembershipEvent.STATUS_SUSPENDED,
            actor=self.user,
            actor_display_name="Registrar",
            occurred_at=self.now + timedelta(days=2),
            effective_at=self.now + timedelta(days=2),
            reason="ILLUSTRATIVE: later recorded suspension",
            source_reference="ILLUSTRATIVE: suspension source",
        )
        record_project_membership_transition(
            membership=membership,
            to_status=ProjectMembershipEvent.STATUS_ENDED,
            actor=self.user,
            actor_display_name="Registrar",
            occurred_at=self.now + timedelta(days=1),
            effective_at=self.now + timedelta(days=3),
            reason="ILLUSTRATIVE: back-entered end with earlier occurrence",
            source_reference="ILLUSTRATIVE: end source",
        )
        result = reconstruct_project_membership(
            membership, self.now + timedelta(days=4), "as_now_understood"
        )
        self.assertEqual(result["status"], "suspended")
        self.assertEqual(result["coverage"], "incomplete")
        self.assertTrue(any(
            item["reason"] == "occurrence_sequence_conflict"
            for item in result["unresolved_events"]
        ))

    def test_c5r_x08_unresolved_predecessor_blocks_later_definite_status(self):
        membership, _ = self.membership()
        lower = self.now + timedelta(days=1)
        upper = self.now + timedelta(days=6)
        record_project_membership_transition(
            membership=membership,
            to_status=ProjectMembershipEvent.STATUS_SUSPENDED,
            actor=self.user,
            actor_display_name="Registrar",
            occurred_at=None,
            effective_at=self.now + timedelta(days=1),
            time_quality=HistoricalEventMixin.TIME_APPROXIMATE,
            source_time_context={
                "source_representation": "ILLUSTRATIVE: original source date/time wording",
                "occurred_at_bounds": {
                    "lower": lower.isoformat(),
                    "upper": upper.isoformat(),
                    "lower_inclusive": True,
                    "upper_inclusive": True,
                }
            },
            reason="ILLUSTRATIVE: approximate suspension date",
            source_reference="ILLUSTRATIVE: source with approximate date",
        )
        record_project_membership_transition(
            membership=membership,
            to_status=ProjectMembershipEvent.STATUS_ENDED,
            actor=self.user,
            actor_display_name="Registrar",
            occurred_at=self.now + timedelta(days=4),
            effective_at=self.now + timedelta(days=4),
            reason="ILLUSTRATIVE: later end event",
            source_reference="ILLUSTRATIVE: later end instrument",
        )
        result = reconstruct_project_membership(membership, self.now + timedelta(days=5), "as_now_understood")
        self.assertEqual(result["coverage"], "incomplete")
        self.assertEqual(result["status"], "active")
        self.assertTrue(any(
            item["reason"] == "predecessor_chronology_unresolved"
            for item in result["unresolved_events"]
        ))

    def test_date_only_requires_source_representation_timezone_and_boundary_semantics(self):
        lower = self.now - timedelta(days=2)
        upper = self.now - timedelta(days=1)
        base = {
            "occurred_at_bounds": {
                "lower": lower.isoformat(),
                "upper": upper.isoformat(),
                "lower_inclusive": True,
                "upper_inclusive": True,
            }
        }
        with self.assertRaises(ValidationError):
            self.membership(
                occurred_at=None,
                time_quality=HistoricalEventMixin.TIME_DATE_ONLY,
                source_time_context={**base, "source_representation": "ILLUSTRATIVE: 1 December 2026"},
            )
        with self.assertRaises(ValidationError):
            self.membership(
                occurred_at=None,
                time_quality=HistoricalEventMixin.TIME_DATE_ONLY,
                source_time_context={**base, "source_timezone": "Africa/Lagos"},
            )
        with self.assertRaises(ValidationError):
            self.membership(
                occurred_at=None,
                time_quality=HistoricalEventMixin.TIME_DATE_ONLY,
                source_time_context={
                    "source_representation": "ILLUSTRATIVE: 1 December 2026",
                    "source_timezone": "Africa/Lagos",
                    "occurred_at_bounds": {
                        "lower": lower.isoformat(),
                        "upper": upper.isoformat(),
                        "upper_inclusive": True,
                    },
                },
            )

    def test_lower_boundary_inclusive_and_exclusive_semantics_are_distinct(self):
        lower = self.now + timedelta(days=1)
        upper = self.now + timedelta(days=2)
        membership, _ = self.membership()
        record_project_membership_transition(
            membership=membership,
            to_status=ProjectMembershipEvent.STATUS_SUSPENDED,
            actor=self.user,
            actor_display_name="Registrar",
            occurred_at=None,
            effective_at=lower,
            time_quality=HistoricalEventMixin.TIME_APPROXIMATE,
            source_time_context={
                "source_representation": "ILLUSTRATIVE: approximately from 4 December",
                "occurred_at_bounds": {
                    "lower": lower.isoformat(),
                    "upper": upper.isoformat(),
                    "lower_inclusive": False,
                    "upper_inclusive": True,
                },
            },
            reason="ILLUSTRATIVE: approximate suspension interval",
            source_reference="ILLUSTRATIVE: source with approximate date",
        )
        at_lower = reconstruct_project_membership(membership, lower, "as_now_understood")
        after_lower = reconstruct_project_membership(membership, lower + timedelta(seconds=1), "as_now_understood")
        self.assertEqual(at_lower["status"], "active")
        self.assertEqual(at_lower["coverage"], "complete")
        self.assertEqual(after_lower["status"], "active")
        self.assertEqual(after_lower["coverage"], "incomplete")

    def test_approximate_occurrence_without_bounds_is_rejected(self):
        with self.assertRaises(ValidationError):
            self.membership(
                occurred_at=None,
                time_quality=HistoricalEventMixin.TIME_APPROXIMATE,
                source_time_context={},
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
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes = list(pool.map(transition, [
                ProjectMembershipEvent.STATUS_SUSPENDED,
                ProjectMembershipEvent.STATUS_ENDED,
            ]))
        connections.close_all()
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

    def test_concurrent_role_lifecycle_transitions_are_serialised(self):
        role, _ = start_role_occupancy(
            project_id=self.project_id,
            individual=self.individual,
            role_code="SITE_ENGINEER",
            role_label="Site Engineer",
            created_by=self.user,
            source_reference="ILLUSTRATIVE: concurrent role appointment",
            actor=self.user,
            actor_display_name="Concurrent registrar",
            occurred_at=self.now,
            effective_at=self.now,
        )
        barrier = Barrier(2)

        def transition(target):
            close_old_connections()
            try:
                barrier.wait(timeout=10)
                return record_role_occupancy_transition(
                    role_occupancy=role,
                    to_status=target,
                    actor=self.user,
                    actor_display_name="Concurrent registrar",
                    occurred_at=self.now + timedelta(minutes=1),
                    effective_at=self.now + timedelta(minutes=1),
                    reason="ILLUSTRATIVE: concurrent role transition",
                    source_reference="ILLUSTRATIVE: concurrent role transition record",
                ).event_sequence
            except ValidationError:
                return "rejected_stale_transition"
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes = list(pool.map(transition, [
                RoleOccupancyEvent.STATUS_SUSPENDED,
                RoleOccupancyEvent.STATUS_ENDED,
            ]))
        connections.close_all()
        events = list(RoleOccupancyEvent.objects.filter(role_occupancy=role).order_by("event_sequence"))
        sequences = [event.event_sequence for event in events]
        self.assertEqual(sequences, list(range(1, len(sequences) + 1)))
        self.assertEqual(len(sequences), len(set(sequences)))
        self.assertEqual(len(outcomes), 2)
        self.assertGreaterEqual(len(events), 2)
