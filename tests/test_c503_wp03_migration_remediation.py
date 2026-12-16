"""WP03 TA-B04 migration-upgrade and rollback-remediation evidence.

These tests run against PostgreSQL through the repository CI service.
The EvidenceLink-only guard is tested at the migration guard function boundary:
a valid WP03 EvidenceLink cannot coexist with empty WP03 target tables under
normal referential-integrity triggers, so the defensive orphan-link state is
injected through a minimal fake historical app registry rather than by
disabling database integrity controls.
"""
import uuid
from importlib import import_module

from django.contrib.auth import get_user_model
from django.db import connection
from django.db.migrations.exceptions import IrreversibleError
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase

from apps.history.grants import (
    ApprovalAuthority,
    ApprovalAuthorityRevision,
    ApprovalAuthorityScope,
    ScopeSchemaVersion,
)


HISTORY_0016 = "0016_c503_wp01_wp02_corrective_integrity"
HISTORY_0017 = "0017_c503_wp03_typed_scope_assertions_mapping"


class C503WP03MigrationRemediationTests(TransactionTestCase):
    reset_sequences = True

    def tearDown(self):
        executor = MigrationExecutor(connection)
        executor.migrate(executor.loader.graph.leaf_nodes())
        super().tearDown()

    def _targets(self, history_migration):
        executor = MigrationExecutor(connection)
        latest_targets = executor.loader.graph.leaf_nodes()
        return [
            target for target in latest_targets if target[0] != "history"
        ] + [("history", history_migration)]

    def _migrate_history(self, history_migration):
        executor = MigrationExecutor(connection)
        executor.migrate(self._targets(history_migration))

    def _create_wp01_wp02_records(self, suffix):
        user = get_user_model().objects.create_user(
            username=f"ta-b04-{suffix}"
        )
        project_id = uuid.uuid4()
        schema = ScopeSchemaVersion.objects.create(
            project_id=project_id,
            schema_code=f"TA-B04-SCHEMA-{suffix}",
            version_label="1.0",
            definition={
                "dimensions": [
                    {
                        "code": "work_package",
                        "value_type": "string",
                        "operators": ["eq"],
                    }
                ]
            },
            comparison_semantics_version="1",
            source_reference=f"ILLUSTRATIVE: TA-B04 schema {suffix}",
            created_by=user,
        )
        authority = ApprovalAuthority.objects.create(
            project_id=project_id,
            grant_reference=f"ILLUSTRATIVE-TA-B04-{suffix}",
            created_by=user,
        )
        revision = ApprovalAuthorityRevision.objects.create(
            authority=authority,
            project_id=project_id,
            revision_label="1",
            permitted_action={"code": "approve_work"},
            matter_conditions={},
            subject_conditions={},
            limits_conditions={},
            issuer_name="ILLUSTRATIVE: Project Director",
            external_instrument_identity=f"ILLUSTRATIVE: TA-B04-{suffix}",
            source_reference=f"ILLUSTRATIVE: grant instrument {suffix}",
            source_location={"page": 1, "clause": "1.1"},
            scope_schema_version=schema,
            created_by=user,
        )
        return user, project_id, schema, authority, revision

    def test_ta_b04_populated_0016_to_0017_upgrade_preserves_wp01_wp02_records(self):
        if connection.vendor != "postgresql":
            self.skipTest("TA-B04 populated predecessor upgrade requires PostgreSQL.")

        self._migrate_history(HISTORY_0016)
        user, project_id, schema, authority, revision = self._create_wp01_wp02_records("upgrade")

        before = {
            "schema_version_id": schema.version_id,
            "schema_id": schema.schema_id,
            "schema_code": schema.schema_code,
            "schema_definition": schema.definition,
            "schema_semantics": schema.comparison_semantics_version,
            "schema_digest": schema.canonical_sha256,
            "authority_id": authority.authority_id,
            "authority_project": authority.project_id,
            "authority_reference": authority.grant_reference,
            "revision_id": revision.revision_id,
            "revision_project": revision.project_id,
            "revision_authority": revision.authority_id,
            "revision_action": revision.permitted_action,
            "revision_matter": revision.matter_conditions,
            "revision_subject": revision.subject_conditions,
            "revision_limits": revision.limits_conditions,
            "revision_schema_pin": revision.scope_schema_version_id,
        }

        self._migrate_history(HISTORY_0017)

        schema_after = ScopeSchemaVersion.objects.get(pk=before["schema_version_id"])
        authority_after = ApprovalAuthority.objects.get(pk=before["authority_id"])
        revision_after = ApprovalAuthorityRevision.objects.get(pk=before["revision_id"])

        self.assertEqual(schema_after.schema_id, before["schema_id"])
        self.assertEqual(schema_after.schema_code, before["schema_code"])
        self.assertEqual(schema_after.definition, before["schema_definition"])
        self.assertEqual(schema_after.comparison_semantics_version, before["schema_semantics"])
        self.assertEqual(schema_after.canonical_sha256, before["schema_digest"])
        self.assertEqual(authority_after.project_id, before["authority_project"])
        self.assertEqual(authority_after.grant_reference, before["authority_reference"])
        self.assertEqual(revision_after.project_id, before["revision_project"])
        self.assertEqual(revision_after.authority_id, before["revision_authority"])
        self.assertEqual(revision_after.permitted_action, before["revision_action"])
        self.assertEqual(revision_after.matter_conditions, before["revision_matter"])
        self.assertEqual(revision_after.subject_conditions, before["revision_subject"])
        self.assertEqual(revision_after.limits_conditions, before["revision_limits"])
        self.assertEqual(revision_after.scope_schema_version_id, before["revision_schema_pin"])
        self.assertEqual(revision_after.scope_schema_version_id, schema_after.version_id)

        table_names = set(connection.introspection.table_names())
        self.assertTrue(
            {
                "history_approvalauthorityscope",
                "history_unresolvedscopeassertion",
                "history_unresolvedscopeassertionresolution",
                "history_approvalauthorityscopesourcemapping",
                "history_approvalauthorityscopesourcemappingcorrection",
            }.issubset(table_names)
        )

    def test_ta_b04_empty_wp03_migration_executor_rollback_completes_before_any_history_exists(self):
        if connection.vendor != "postgresql":
            self.skipTest("TA-B04 migration executor rollback requires PostgreSQL.")

        self._migrate_history(HISTORY_0016)
        self._migrate_history(HISTORY_0017)

        wp03_tables = {
            "history_approvalauthorityscope",
            "history_unresolvedscopeassertion",
            "history_unresolvedscopeassertionresolution",
            "history_approvalauthorityscopesourcemapping",
            "history_approvalauthorityscopesourcemappingcorrection",
        }
        before = set(connection.introspection.table_names())
        self.assertTrue(wp03_tables.issubset(before))

        self._migrate_history(HISTORY_0016)

        after = set(connection.introspection.table_names())
        self.assertTrue(wp03_tables.isdisjoint(after))

    def test_ta_b04_populated_wp03_record_blocks_migration_executor_rollback_before_ddl(self):
        if connection.vendor != "postgresql":
            self.skipTest("TA-B04 populated rollback guard requires PostgreSQL.")

        self._migrate_history(HISTORY_0016)
        self._migrate_history(HISTORY_0017)
        user, project_id, schema, authority, revision = self._create_wp01_wp02_records("rollback")

        scope = ApprovalAuthorityScope.objects.create(
            project_id=project_id,
            revision=revision,
            schema_version=schema,
            dimension_code="work_package",
            typed_value="WP-TA-B04",
            comparison_operator="eq",
            created_by=user,
        )

        with self.assertRaises(IrreversibleError):
            self._migrate_history(HISTORY_0016)

        self.assertTrue(
            ApprovalAuthorityScope.objects.filter(pk=scope.scope_id).exists()
        )
        self.assertIn(
            "history_approvalauthorityscope",
            connection.introspection.table_names(),
        )

    def test_ta_b04_evidencelink_only_rollback_guard_branch_is_explicitly_exercised(self):
        migration = import_module(
            "apps.history.migrations.0017_c503_wp03_typed_scope_assertions_mapping"
        )

        class EmptyManager:
            def exists(self):
                return False

        class EvidenceLinkManager:
            def filter(self, **kwargs):
                self.kwargs = kwargs
                return self

            def exists(self):
                return True

        class EmptyWP03Model:
            objects = EmptyManager()

        class EvidenceLinkModel:
            objects = EvidenceLinkManager()

        class FakeHistoricalApps:
            def get_model(self, app_label, model_name):
                if app_label == "history":
                    return EmptyWP03Model
                if app_label == "evidence" and model_name == "EvidenceLink":
                    return EvidenceLinkModel
                raise LookupError((app_label, model_name))

        with self.assertRaises(IrreversibleError) as raised:
            migration.reverse_wp03_if_empty(FakeHistoricalApps(), None)

        self.assertIn("EvidenceLinks exist", str(raised.exception))
