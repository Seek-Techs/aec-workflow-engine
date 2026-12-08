"""PostgreSQL populated-baseline upgrade preservation for C5-IMPL-03.

This test intentionally moves only the history app to 0014, seeds existing
decision records, then upgrades history through 0016 and verifies preservation.
"""
import hashlib
import json
import uuid

from django.contrib.auth import get_user_model
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase
from django.utils import timezone

from apps.decisions.models import DecisionBasisSnapshot, ReviewDecision


class C503PopulatedBaselineUpgradeTests(TransactionTestCase):
    reset_sequences = True

    def tearDown(self):
        executor = MigrationExecutor(connection)
        executor.migrate(executor.loader.graph.leaf_nodes())
        super().tearDown()

    def test_populated_0014_upgrade_preserves_decision_and_basis_snapshot(self):
        if connection.vendor != "postgresql":
            self.skipTest("The populated-baseline migration evidence is PostgreSQL-specific.")

        executor = MigrationExecutor(connection)
        latest_targets = executor.loader.graph.leaf_nodes()
        history_target = ("history", "0014_c5_impl_02r_membership_role_remediation")
        downgrade_targets = [target for target in latest_targets if target[0] != "history"] + [history_target]
        executor.migrate(downgrade_targets)

        user = get_user_model().objects.create_user(username="c503-populated-upgrade")
        decision = ReviewDecision.objects.create(
            project_id=uuid.uuid4(),
            target_type="ILLUSTRATIVE: observation",
            target_record_id=__import__("uuid").uuid4(),
            target_revision_id=__import__("uuid").uuid4(),
            decision_kind=ReviewDecision.KIND_REVIEW,
            outcome=ReviewDecision.OUTCOME_NOTED,
            comments="ILLUSTRATIVE: pre-existing decision before C5-IMPL-03 corrective migration",
            decided_by=user,
            occurred_at=timezone.now(),
        )
        snapshot_data = {
            "decision_id": str(decision.decision_id),
            "project_id": str(decision.project_id),
            "basis": "ILLUSTRATIVE: preserved decision context",
        }
        snapshot_hash = hashlib.sha256(
            json.dumps(snapshot_data, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest()
        snapshot = DecisionBasisSnapshot.objects.create(
            decision=decision,
            captured_by=user,
            captured_at=timezone.now(),
            decision_snapshot=snapshot_data,
            snapshot_hash=snapshot_hash,
        )
        before = {
            "decision_id": decision.decision_id,
            "decision_project": decision.project_id,
            "decision_target": decision.target_record_id,
            "decision_revision": decision.target_revision_id,
            "decision_outcome": decision.outcome,
            "snapshot_id": snapshot.snapshot_id,
            "snapshot_data": snapshot.decision_snapshot,
            "snapshot_hash": snapshot.snapshot_hash,
        }

        executor = MigrationExecutor(connection)
        executor.migrate(latest_targets)

        decision_after = ReviewDecision.objects.get(pk=before["decision_id"])
        snapshot_after = DecisionBasisSnapshot.objects.get(pk=before["snapshot_id"])
        self.assertEqual(decision_after.project_id, before["decision_project"])
        self.assertEqual(decision_after.target_record_id, before["decision_target"])
        self.assertEqual(decision_after.target_revision_id, before["decision_revision"])
        self.assertEqual(decision_after.outcome, before["decision_outcome"])
        self.assertEqual(snapshot_after.decision_snapshot, before["snapshot_data"])
        self.assertEqual(snapshot_after.snapshot_hash, before["snapshot_hash"])
