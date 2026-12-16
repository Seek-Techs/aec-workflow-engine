import uuid
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import DatabaseError, IntegrityError, connection, transaction
from django.test import TestCase
from django.utils import timezone

from apps.evidence.models import EvidenceAsset, EvidenceLink
from apps.evidence.services import EvidenceLinkError, create_evidence_link, withdraw_evidence_link
from apps.history.grant_scope_services import (
    correct_scope_mapping_metadata,
    record_non_typed_scope_resolution,
    record_typed_scope_resolution,
)
from apps.history.grants import (
    ApprovalAuthority,
    ApprovalAuthorityRevision,
    ApprovalAuthorityScope,
    ApprovalAuthorityScopeSourceMapping,
    ApprovalAuthorityScopeSourceMappingCorrection,
    ScopeSchemaVersion,
    UnresolvedScopeAssertion,
    UnresolvedScopeAssertionResolution,
    resolve_scope_json_pointer,
)


class C503WP03TypedScopeTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="c503-wp03")
        self.project = uuid.uuid4()
        self.schema = ScopeSchemaVersion.objects.create(
            project_id=self.project,
            schema_code="AUTH_SCOPE",
            version_label="1.0",
            definition={
                "dimensions": [
                    {"code": "work_package", "value_type": "string", "operators": ["eq", "in"]},
                    {"code": "cost_limit", "value_type": "decimal", "operators": ["lte"], "precision": 8, "scale": 2},
                ]
            },
            comparison_semantics_version="1",
            source_reference="ILLUSTRATIVE: scope schema",
            created_by=self.user,
        )
        self.authority = ApprovalAuthority.objects.create(
            project_id=self.project, created_by=self.user, grant_reference="ILLUSTRATIVE: GRANT-01"
        )
        self.revision = ApprovalAuthorityRevision.objects.create(
            authority=self.authority,
            project_id=self.project,
            revision_label="1",
            permitted_action={"code": "approve_work", "area": "N1", "amount": "1250.50"},
            matter_conditions={"clause": "4.1"},
            subject_conditions={"subject": "contractor"},
            limits_conditions={"limit": "ILLUSTRATIVE"},
            issuer_name="ILLUSTRATIVE: Director",
            external_instrument_identity="ILLUSTRATIVE: INSTRUMENT-01",
            source_reference="ILLUSTRATIVE: grant source",
            source_location={"page": 2, "clause": "4.1"},
            scope_schema_version=self.schema,
            created_by=self.user,
        )

    def create_scope(self, **overrides):
        values = {
            "project_id": self.project,
            "revision": self.revision,
            "schema_version": self.schema,
            "dimension_code": "work_package",
            "typed_value": "N1-DRAIN",
            "comparison_operator": "eq",
            "created_by": self.user,
        }
        values.update(overrides)
        return ApprovalAuthorityScope.objects.create(**values)

    def create_assertion(self, **overrides):
        values = {
            "project_id": self.project,
            "revision": self.revision,
            "source_field_name": "permitted_action",
            "source_json_pointer": "/code",
            "original_wording": "approve_work",
            "reason": "The source assertion requires interpretation.",
            "source_reference": "ILLUSTRATIVE: source clause 4.1",
            "created_by": self.user,
        }
        values.update(overrides)
        return UnresolvedScopeAssertion.objects.create(**values)

    def create_mapping(self, scope, **overrides):
        values = {
            "project_id": self.project,
            "revision": self.revision,
            "source_field_name": "permitted_action",
            "source_json_pointer": "/code",
            "target_scope": scope,
            "mapping_reason": "The source value supports this typed scope.",
            "source_reference": "ILLUSTRATIVE: source clause 4.1",
            "created_by": self.user,
        }
        values.update(overrides)
        return ApprovalAuthorityScopeSourceMapping.objects.create(**values)

    def create_resolution(self, assertion, **overrides):
        values = {
            "project_id": self.project,
            "assertion": assertion,
            "sequence_no": 1,
            "disposition_code": UnresolvedScopeAssertionResolution.DISPOSITION_UNRESOLVED,
            "materiality_outcome": UnresolvedScopeAssertionResolution.MATERIALITY_UNASSESSED,
            "reason": "The source meaning remains unresolved.",
            "source_reference": "ILLUSTRATIVE: review record",
            "actor": self.user,
            "actor_kind": "individual",
            "actor_display_name": self.user.get_username(),
            "occurred_at": timezone.now(),
            "time_quality": "exact",
        }
        values.update(overrides)
        return UnresolvedScopeAssertionResolution.objects.create(**values)

    def test_typed_scope_requires_exact_parent_schema_pin(self):
        scope = self.create_scope()
        self.assertEqual(scope.schema_version_id, self.revision.scope_schema_version_id)

    def test_typed_scope_rejects_schema_not_pinned_to_parent(self):
        other_schema = ScopeSchemaVersion.objects.create(
            project_id=self.project,
            schema_code="AUTH_SCOPE",
            version_label="2.0",
            schema_id=self.schema.schema_id,
            definition=self.schema.definition,
            comparison_semantics_version="2",
            source_reference="ILLUSTRATIVE: later schema",
            created_by=self.user,
        )
        with self.assertRaises(ValidationError):
            self.create_scope(schema_version=other_schema)

    def test_typed_scope_decimal_is_exact_canonical_string(self):
        scope = self.create_scope(
            dimension_code="cost_limit",
            typed_value="1250.5",
            comparison_operator="lte",
        )
        self.assertEqual(scope.typed_value, "1250.5")
        self.assertEqual(Decimal(scope.typed_value), Decimal("1250.5"))

    def test_typed_scope_rejects_float_and_noncanonical_decimal(self):
        for value in (1250.5, "012.5", "12.50", "1e2", "-0"):
            with self.subTest(value=value):
                with self.assertRaises(ValidationError):
                    self.create_scope(
                        dimension_code="cost_limit",
                        typed_value=value,
                        comparison_operator="lte",
                    )

    def test_unresolved_assertion_can_exist_without_schema_pin(self):
        # Build an unresolved-only revision through a separate immutable grant.
        authority = ApprovalAuthority.objects.create(project_id=uuid.uuid4(), created_by=self.user)
        project = authority.project_id
        revision = ApprovalAuthorityRevision.objects.create(
            authority=authority,
            project_id=project,
            revision_label="UNRESOLVED-ONLY",
            permitted_action={"code": "approve_work"},
            issuer_name="ILLUSTRATIVE: Director",
            external_instrument_identity="ILLUSTRATIVE: INSTRUMENT-02",
            source_reference="ILLUSTRATIVE: grant source",
            source_location={"page": 1},
            created_by=self.user,
        )
        assertion = self.create_assertion(
            project_id=project,
            revision=revision,
            source_json_pointer="/code",
        )
        self.assertIsNone(revision.scope_schema_version_id)
        self.assertEqual(assertion.revision_id, revision.revision_id)

    def test_pointer_resolver_supports_root_escaped_and_empty_keys(self):
        value = {"a/b": {"~key": [10, 20]}, "": "empty-key"}
        self.assertEqual(resolve_scope_json_pointer(value, ""), value)
        self.assertEqual(resolve_scope_json_pointer(value, "/a~1b/~0key/1"), 20)
        self.assertEqual(resolve_scope_json_pointer(value, "/"), "empty-key")

    def test_pointer_resolver_rejects_invalid_escape_and_array_index(self):
        value = {"items": ["a", "b"]}
        for pointer in ("/items/01", "/items/-", "/items/2", "/items/~2", "items/0", "/missing"):
            with self.subTest(pointer=pointer):
                with self.assertRaises(ValidationError):
                    resolve_scope_json_pointer(value, pointer)

    def test_assertion_rejects_structurally_invalid_pointer(self):
        with self.assertRaises(ValidationError):
            self.create_assertion(source_json_pointer="/missing")

    def test_source_mapping_allows_many_to_many_cardinality_without_duplicate_edges(self):
        first_scope = self.create_scope()
        second_scope = self.create_scope()
        first = self.create_mapping(first_scope, source_json_pointer="/code")
        second = self.create_mapping(second_scope, source_json_pointer="/code")
        third = self.create_mapping(first_scope, source_json_pointer="/area")
        self.assertEqual(ApprovalAuthorityScopeSourceMapping.objects.filter(revision=self.revision).count(), 3)
        if connection.vendor == "postgresql":
            with self.assertRaises(IntegrityError):
                with transaction.atomic():
                    with connection.cursor() as cursor:
                        cursor.execute(
                            """INSERT INTO history_approvalauthorityscopesourcemapping
                            (mapping_id, project_id, source_field_name, source_json_pointer,
                             mapping_reason, source_reference, correction_reason, occurred_at, recorded_at,
                             creator_identity_id, creator_account_binding_id, creator_binding_status_event_id,
                             creator_attribution_status, created_by_id, revision_id, supersedes_mapping_id, target_scope_id)
                            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                            [uuid.uuid4(), self.project, "permitted_action", "/code",
                             "ILLUSTRATIVE: duplicate edge", "ILLUSTRATIVE: direct SQL", "",
                             None, timezone.now(), None, None, None, "account_only_unverified",
                             self.user.pk, self.revision.revision_id, None, first_scope.scope_id],
                        )
        else:
            with self.assertRaises(ValidationError):
                self.create_mapping(first_scope, source_json_pointer="/code")
        self.assertTrue(first.mapping_id)
        self.assertTrue(second.mapping_id)
        self.assertTrue(third.mapping_id)

    def test_mapping_edge_and_target_must_use_same_revision(self):
        other_authority = ApprovalAuthority.objects.create(project_id=self.project, created_by=self.user)
        other_revision = ApprovalAuthorityRevision.objects.create(
            authority=other_authority,
            project_id=self.project,
            revision_label="2",
            permitted_action={"code": "approve_work"},
            issuer_name="ILLUSTRATIVE: Director",
            external_instrument_identity="ILLUSTRATIVE: INSTRUMENT-03",
            source_reference="ILLUSTRATIVE: grant source",
            source_location={"page": 3},
            scope_schema_version=self.schema,
            created_by=self.user,
        )
        other_scope = self.create_scope(revision=other_revision)
        with self.assertRaises(ValidationError):
            self.create_mapping(other_scope)

    def test_resolution_chain_is_append_only_and_sequential(self):
        scope = self.create_scope()
        assertion = self.create_assertion()
        mapping = self.create_mapping(scope)
        first = self.create_resolution(
            assertion,
            disposition_code=UnresolvedScopeAssertionResolution.DISPOSITION_TYPED,
            materiality_outcome=UnresolvedScopeAssertionResolution.MATERIALITY_NOT_APPLICABLE,
            resulting_scope=scope,
        )
        second = self.create_resolution(
            assertion,
            sequence_no=2,
            supersedes_resolution=first,
            disposition_code=UnresolvedScopeAssertionResolution.DISPOSITION_UNRESOLVED,
            materiality_outcome=UnresolvedScopeAssertionResolution.MATERIALITY_MATERIAL,
            resulting_scope=None,
            reason="The discrepancy remains material and unresolved.",
        )
        self.assertEqual(assertion.resolutions.count(), 2)
        self.assertEqual(second.supersedes_resolution_id, first.resolution_id)
        with self.assertRaises(ValidationError):
            first.reason = "mutated"
            first.save()
        self.assertTrue(mapping.mapping_id)

    def test_typed_resolution_requires_matching_mapping(self):
        scope = self.create_scope()
        assertion = self.create_assertion()
        with self.assertRaises(ValidationError):
            self.create_resolution(
                assertion,
                disposition_code=UnresolvedScopeAssertionResolution.DISPOSITION_TYPED,
                materiality_outcome=UnresolvedScopeAssertionResolution.MATERIALITY_NOT_APPLICABLE,
                resulting_scope=scope,
            )

    def test_resolution_dispositions_reject_arbitrary_values(self):
        assertion = self.create_assertion()
        with self.assertRaises(ValidationError):
            self.create_resolution(assertion, disposition_code="approved_by_someone")

    def test_same_key_mapping_metadata_correction_is_separate_immutable_history(self):
        scope = self.create_scope()
        mapping = self.create_mapping(scope)
        correction = correct_scope_mapping_metadata(
            mapping,
            correction_data={
                "corrected_mapping_reason": "Corrected rationale.",
                "corrected_source_reference": "ILLUSTRATIVE: corrected provenance",
                "correction_reason": "The first rationale was incomplete.",
                "actor": self.user,
                "actor_kind": "individual",
                "actor_display_name": self.user.get_username(),
                "occurred_at": timezone.now(),
                "time_quality": "exact",
            },
        )
        self.assertEqual(mapping.metadata_corrections.count(), 1)
        with self.assertRaises(ValidationError):
            correction.delete()

    def test_multiple_evidence_links_can_attach_to_one_assertion(self):
        assertion = self.create_assertion()
        asset = EvidenceAsset.objects.create(
            project_id=self.project,
            file=SimpleUploadedFile("wp03-evidence.txt", b"evidence", content_type="text/plain"),
            file_name="wp03-evidence.txt",
            media_type="text/plain",
            file_size=8,
            content_hash="a" * 64,
            uploaded_by=self.user,
        )
        first = create_evidence_link(
            evidence_asset=asset,
            target_type="unresolved_scope_assertion",
            target_record_id=assertion.assertion_id,
            target_revision_id=self.revision.revision_id,
            purpose=EvidenceLink.PURPOSE_SUPPORTS,
            created_by=self.user,
        )
        second = create_evidence_link(
            evidence_asset=asset,
            target_type="unresolved_scope_assertion",
            target_record_id=assertion.assertion_id,
            target_revision_id=self.revision.revision_id,
            purpose=EvidenceLink.PURPOSE_CONTEXT,
            created_by=self.user,
        )
        self.assertEqual(
            EvidenceLink.objects.filter(
                target_type="unresolved_scope_assertion",
                target_record_id=assertion.assertion_id,
            ).count(),
            2,
        )
        self.assertNotEqual(first.evidence_link_id, second.evidence_link_id)

    def test_evidence_link_service_rejects_cross_project_asset(self):
        assertion = self.create_assertion()
        asset = EvidenceAsset.objects.create(
            project_id=uuid.uuid4(),
            file=SimpleUploadedFile("other-project.txt", b"evidence", content_type="text/plain"),
            file_name="other-project.txt",
            media_type="text/plain",
            file_size=8,
            content_hash="b" * 64,
            uploaded_by=self.user,
        )
        with self.assertRaises(EvidenceLinkError):
            create_evidence_link(
                evidence_asset=asset,
                target_type="unresolved_scope_assertion",
                target_record_id=assertion.assertion_id,
                target_revision_id=self.revision.revision_id,
                purpose=EvidenceLink.PURPOSE_SUPPORTS,
                created_by=self.user,
            )

    def test_postgresql_rejects_direct_scope_project_or_schema_pin_mismatch(self):
        if connection.vendor != "postgresql":
            self.skipTest("Direct integrity trigger test requires PostgreSQL.")
        other_project = uuid.uuid4()
        import json
        with self.assertRaises(DatabaseError):
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute(
                        """INSERT INTO history_approvalauthorityscope
                        (scope_id, project_id, dimension_code, typed_value, comparison_operator,
                         subject_reference, source_wording, occurred_at, recorded_at,
                         creator_identity_id, creator_account_binding_id, creator_binding_status_event_id,
                         creator_attribution_status, created_by_id, revision_id, schema_version_id)
                        VALUES (%s,%s,%s,%s::jsonb,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                        [uuid.uuid4(), other_project, "work_package", json.dumps("N1-DRAIN"), "eq",
                         "", "", None, timezone.now(), None, None, None, "account_only_unverified",
                         self.user.pk, self.revision.revision_id, self.schema.version_id],
                    )

    def test_postgresql_rejects_direct_invalid_json_pointer(self):
        if connection.vendor != "postgresql":
            self.skipTest("Direct integrity trigger test requires PostgreSQL.")
        import json
        with self.assertRaises(DatabaseError):
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute(
                        """INSERT INTO history_unresolvedscopeassertion
                        (assertion_id, project_id, source_field_name, source_json_pointer,
                         original_wording, reason, source_reference, occurred_at, recorded_at,
                         creator_identity_id, creator_account_binding_id, creator_binding_status_event_id,
                         creator_attribution_status, created_by_id, disputed_scope_id, revision_id)
                        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                        [uuid.uuid4(), self.project, "permitted_action", "/missing", "",
                         "ILLUSTRATIVE: direct SQL bypass attempt", "ILLUSTRATIVE: direct SQL",
                         None, timezone.now(), None, None, None, "account_only_unverified",
                         self.user.pk, None, self.revision.revision_id],
                    )

    def test_postgresql_rejects_direct_update_of_immutable_scope(self):
        if connection.vendor != "postgresql":
            self.skipTest("Direct integrity trigger test requires PostgreSQL.")
        scope = self.create_scope()
        with self.assertRaises(DatabaseError):
            with transaction.atomic():
                ApprovalAuthorityScope.objects.filter(pk=scope.pk).update(typed_value="TAMPERED")


    def test_mapping_changed_edge_uses_a_new_superseding_row(self):
        scope = self.create_scope()
        original = self.create_mapping(scope, source_json_pointer="/code")
        corrected = self.create_mapping(
            scope,
            source_json_pointer="/area",
            supersedes_mapping=original,
            correction_reason="The source location was corrected.",
        )
        self.assertEqual(corrected.supersedes_mapping_id, original.mapping_id)
        self.assertTrue(ApprovalAuthorityScopeSourceMapping.objects.filter(pk=original.pk).exists())

    def test_postgresql_resolution_chain_rejects_second_root(self):
        if connection.vendor != "postgresql":
            self.skipTest("Direct integrity trigger test requires PostgreSQL.")
        assertion = self.create_assertion()
        self.create_resolution(assertion)
        with self.assertRaises(DatabaseError):
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute(
                        """INSERT INTO history_unresolvedscopeassertionresolution
                        (resolution_id, project_id, sequence_no, disposition_code, materiality_outcome,
                         reason, source_reference, actor_kind, actor_display_name, actor_organisation_id,
                         occurred_at, recorded_at, time_quality, effective_at, actor_id, assertion_id,
                         resulting_scope_id, supersedes_resolution_id)
                        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                        [uuid.uuid4(), self.project, 1, "unable_to_resolve", "unassessed",
                         "ILLUSTRATIVE: duplicate root", "ILLUSTRATIVE: direct SQL",
                         "individual", self.user.get_username(), None, timezone.now(), timezone.now(),
                         "exact", None, self.user.pk, assertion.assertion_id, None, None],
                    )

    def test_postgresql_json_pointer_resolver_matches_application_vectors(self):
        if connection.vendor != "postgresql":
            self.skipTest("Direct PostgreSQL resolver test requires PostgreSQL.")
        import json
        value = {"a/b": {"~key": [10, 20]}, "": "empty-key"}
        vectors = [("", value), ("/a~1b/~0key/1", 20), ("/", "empty-key")]
        with connection.cursor() as cursor:
            for pointer, expected in vectors:
                cursor.execute(
                    "SELECT c503_wp03_resolve_json_pointer(%s::jsonb, %s)",
                    [json.dumps(value), pointer],
                )
                actual = cursor.fetchone()[0]
                if isinstance(actual, str):
                    actual = json.loads(actual)
                self.assertEqual(actual, expected)
        with self.assertRaises(DatabaseError):
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute(
                        "SELECT c503_wp03_resolve_json_pointer(%s::jsonb, %s)",
                        [json.dumps({"items": ["a", "b"]}), "/items/01"],
                    )

    def test_postgresql_evidence_link_rejects_wrong_revision_and_reassignment(self):
        if connection.vendor != "postgresql":
            self.skipTest("Direct integrity trigger test requires PostgreSQL.")
        assertion = self.create_assertion()
        asset = EvidenceAsset.objects.create(
            project_id=self.project,
            file=SimpleUploadedFile("wp03-evidence-2.txt", b"evidence", content_type="text/plain"),
            file_name="wp03-evidence-2.txt",
            media_type="text/plain",
            file_size=8,
            content_hash="c" * 64,
            uploaded_by=self.user,
        )
        with self.assertRaises(DatabaseError):
            with transaction.atomic():
                EvidenceLink.objects.create(
                    evidence_asset=asset,
                    target_type="unresolved_scope_assertion",
                    target_record_id=assertion.assertion_id,
                    target_revision_id=uuid.uuid4(),
                    purpose=EvidenceLink.PURPOSE_SUPPORTS,
                    created_by=self.user,
                )
        valid = create_evidence_link(
            evidence_asset=asset,
            target_type="unresolved_scope_assertion",
            target_record_id=assertion.assertion_id,
            target_revision_id=self.revision.revision_id,
            purpose=EvidenceLink.PURPOSE_SUPPORTS,
            created_by=self.user,
        )
        with self.assertRaises(DatabaseError):
            with transaction.atomic():
                EvidenceLink.objects.filter(pk=valid.pk).update(target_revision_id=uuid.uuid4())

    def test_evidence_link_withdrawal_requires_and_preserves_event(self):
        assertion = self.create_assertion()
        asset = EvidenceAsset.objects.create(
            project_id=self.project,
            file=SimpleUploadedFile("wp03-evidence-3.txt", b"evidence", content_type="text/plain"),
            file_name="wp03-evidence-3.txt",
            media_type="text/plain",
            file_size=8,
            content_hash="d" * 64,
            uploaded_by=self.user,
        )
        link = create_evidence_link(
            evidence_asset=asset,
            target_type="unresolved_scope_assertion",
            target_record_id=assertion.assertion_id,
            target_revision_id=self.revision.revision_id,
            purpose=EvidenceLink.PURPOSE_CONTEXT,
            created_by=self.user,
        )
        withdrawn = withdraw_evidence_link(
            evidence_link_id=link.evidence_link_id,
            withdrawn_by=self.user,
            reason="The link was attached in error.",
        )
        self.assertIsNotNone(withdrawn.withdrawn_at)
        self.assertTrue(hasattr(withdrawn, "withdrawal_event"))


    def test_wp03_migration_rollback_is_blocked_after_historical_data_exists(self):
        from importlib import import_module
        from django.apps import apps as global_apps
        from django.db.migrations.exceptions import IrreversibleError

        migration = import_module(
            "apps.history.migrations.0017_c503_wp03_typed_scope_assertions_mapping"
        )
        self.create_scope()
        with self.assertRaises(IrreversibleError):
            migration.reverse_wp03_if_empty(global_apps, None)


    def _raw_scope_insert(self, *, project_id=None, schema_version_id=None, revision_id=None):
        import json
        with connection.cursor() as cursor:
            cursor.execute(
                """INSERT INTO history_approvalauthorityscope
                (scope_id, project_id, dimension_code, typed_value, comparison_operator,
                 subject_reference, source_wording, occurred_at, recorded_at,
                 creator_identity_id, creator_account_binding_id, creator_binding_status_event_id,
                 creator_attribution_status, created_by_id, revision_id, schema_version_id)
                VALUES (%s,%s,%s,%s::jsonb,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                [uuid.uuid4(), project_id or self.project, "work_package", json.dumps("N1-DRAIN"), "eq",
                 "", "", None, timezone.now(), None, None, None, "account_only_unverified",
                 self.user.pk, revision_id or self.revision.revision_id,
                 schema_version_id or self.schema.version_id],
            )

    def _raw_assertion_insert(self, *, project_id=None, revision_id=None, disputed_scope_id=None):
        with connection.cursor() as cursor:
            cursor.execute(
                """INSERT INTO history_unresolvedscopeassertion
                (assertion_id, project_id, source_field_name, source_json_pointer,
                 original_wording, reason, source_reference, occurred_at, recorded_at,
                 creator_identity_id, creator_account_binding_id, creator_binding_status_event_id,
                 creator_attribution_status, created_by_id, disputed_scope_id, revision_id)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                [uuid.uuid4(), project_id or self.project, "permitted_action", "/code", "",
                 "ILLUSTRATIVE: direct SQL assertion", "ILLUSTRATIVE: direct SQL",
                 None, timezone.now(), None, None, None, "account_only_unverified",
                 self.user.pk, disputed_scope_id, revision_id or self.revision.revision_id],
            )

    def _raw_mapping_insert(self, *, project_id=None, revision_id=None, target_scope_id=None,
                            source_pointer="/code", supersedes_mapping_id=None):
        with connection.cursor() as cursor:
            cursor.execute(
                """INSERT INTO history_approvalauthorityscopesourcemapping
                (mapping_id, project_id, source_field_name, source_json_pointer,
                 mapping_reason, source_reference, correction_reason, occurred_at, recorded_at,
                 creator_identity_id, creator_account_binding_id, creator_binding_status_event_id,
                 creator_attribution_status, created_by_id, revision_id, supersedes_mapping_id, target_scope_id)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                [uuid.uuid4(), project_id or self.project, "permitted_action", source_pointer,
                 "ILLUSTRATIVE: direct SQL mapping", "ILLUSTRATIVE: direct SQL",
                 "ILLUSTRATIVE: correction" if supersedes_mapping_id else "",
                 None, timezone.now(), None, None, None, "account_only_unverified",
                 self.user.pk, revision_id or self.revision.revision_id,
                 supersedes_mapping_id, target_scope_id],
            )

    def test_postgresql_rejects_scope_with_schema_other_than_parent_pin(self):
        if connection.vendor != "postgresql":
            self.skipTest("Direct integrity trigger test requires PostgreSQL.")
        other_schema = ScopeSchemaVersion.objects.create(
            project_id=self.project,
            schema_code="AUTH_SCOPE",
            version_label="3.0",
            definition=self.schema.definition,
            comparison_semantics_version="3",
            source_reference="ILLUSTRATIVE: other schema",
            created_by=self.user,
        )
        with self.assertRaises(DatabaseError):
            with transaction.atomic():
                self._raw_scope_insert(schema_version_id=other_schema.version_id)

    def test_postgresql_rejects_assertion_disputed_scope_from_other_revision(self):
        if connection.vendor != "postgresql":
            self.skipTest("Direct integrity trigger test requires PostgreSQL.")
        authority = ApprovalAuthority.objects.create(project_id=self.project, created_by=self.user)
        other_revision = ApprovalAuthorityRevision.objects.create(
            authority=authority,
            project_id=self.project,
            revision_label="DISPUTED-SCOPE",
            permitted_action={"code": "approve_work"},
            issuer_name="ILLUSTRATIVE: Director",
            external_instrument_identity="ILLUSTRATIVE: INSTRUMENT-DISPUTED",
            source_reference="ILLUSTRATIVE: source",
            source_location={"page": 4},
            scope_schema_version=self.schema,
            created_by=self.user,
        )
        disputed = self.create_scope(revision=other_revision)
        with self.assertRaises(DatabaseError):
            with transaction.atomic():
                self._raw_assertion_insert(disputed_scope_id=disputed.scope_id)

    def test_postgresql_rejects_mapping_target_from_other_revision(self):
        if connection.vendor != "postgresql":
            self.skipTest("Direct integrity trigger test requires PostgreSQL.")
        authority = ApprovalAuthority.objects.create(project_id=self.project, created_by=self.user)
        other_revision = ApprovalAuthorityRevision.objects.create(
            authority=authority,
            project_id=self.project,
            revision_label="MAPPING-TARGET",
            permitted_action={"code": "approve_work"},
            issuer_name="ILLUSTRATIVE: Director",
            external_instrument_identity="ILLUSTRATIVE: INSTRUMENT-MAPPING",
            source_reference="ILLUSTRATIVE: source",
            source_location={"page": 5},
            scope_schema_version=self.schema,
            created_by=self.user,
        )
        other_scope = self.create_scope(revision=other_revision)
        with self.assertRaises(DatabaseError):
            with transaction.atomic():
                self._raw_mapping_insert(target_scope_id=other_scope.scope_id)

    def test_postgresql_rejects_resolution_resulting_scope_from_other_revision(self):
        if connection.vendor != "postgresql":
            self.skipTest("Direct integrity trigger test requires PostgreSQL.")
        assertion = self.create_assertion()
        authority = ApprovalAuthority.objects.create(project_id=self.project, created_by=self.user)
        other_revision = ApprovalAuthorityRevision.objects.create(
            authority=authority,
            project_id=self.project,
            revision_label="RESOLUTION-TARGET",
            permitted_action={"code": "approve_work"},
            issuer_name="ILLUSTRATIVE: Director",
            external_instrument_identity="ILLUSTRATIVE: INSTRUMENT-RESOLUTION",
            source_reference="ILLUSTRATIVE: source",
            source_location={"page": 6},
            scope_schema_version=self.schema,
            created_by=self.user,
        )
        other_scope = self.create_scope(revision=other_revision)
        with self.assertRaises(DatabaseError):
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute(
                        """INSERT INTO history_unresolvedscopeassertionresolution
                        (resolution_id, project_id, sequence_no, disposition_code, materiality_outcome,
                         reason, source_reference, actor_kind, actor_display_name, actor_organisation_id,
                         occurred_at, recorded_at, time_quality, effective_at, actor_id, assertion_id,
                         resulting_scope_id, supersedes_resolution_id)
                        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                        [uuid.uuid4(), self.project, 1, "typed_scope_recorded", "not_applicable",
                         "ILLUSTRATIVE: wrong revision", "ILLUSTRATIVE: direct SQL",
                         "individual", self.user.get_username(), None, timezone.now(), timezone.now(),
                         "exact", None, self.user.pk, assertion.assertion_id, other_scope.scope_id, None],
                    )

    def test_postgresql_rejects_mapping_correction_sequence_gap(self):
        if connection.vendor != "postgresql":
            self.skipTest("Direct integrity trigger test requires PostgreSQL.")
        scope = self.create_scope()
        mapping = self.create_mapping(scope)
        with self.assertRaises(DatabaseError):
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute(
                        """INSERT INTO history_approvalauthorityscopesourcemappingcorrection
                        (correction_id, project_id, correction_sequence, corrected_mapping_reason,
                         corrected_source_reference, correction_reason, actor_kind, actor_display_name,
                         actor_organisation_id, occurred_at, recorded_at, time_quality, actor_id, mapping_id)
                        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                        [uuid.uuid4(), self.project, 2, "ILLUSTRATIVE: corrected rationale",
                         "ILLUSTRATIVE: corrected source", "ILLUSTRATIVE: correction",
                         "individual", self.user.get_username(), None, timezone.now(), timezone.now(),
                         "exact", self.user.pk, mapping.mapping_id],
                    )

    def test_postgresql_rejects_second_mapping_successor(self):
        if connection.vendor != "postgresql":
            self.skipTest("Direct integrity trigger test requires PostgreSQL.")
        first_scope = self.create_scope()
        second_scope = self.create_scope()
        original = self.create_mapping(first_scope, source_json_pointer="/code")
        self.create_mapping(
            first_scope, source_json_pointer="/area",
            supersedes_mapping=original, correction_reason="First changed edge.",
        )
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                self._raw_mapping_insert(
                    target_scope_id=second_scope.scope_id,
                    source_pointer="/area",
                    supersedes_mapping_id=original.mapping_id,
                )

    def test_postgresql_rejects_missing_wp03_evidence_target(self):
        if connection.vendor != "postgresql":
            self.skipTest("Direct integrity trigger test requires PostgreSQL.")
        asset = EvidenceAsset.objects.create(
            project_id=self.project,
            file=SimpleUploadedFile("missing-target.txt", b"evidence", content_type="text/plain"),
            file_name="missing-target.txt",
            media_type="text/plain",
            file_size=8,
            content_hash="e" * 64,
            uploaded_by=self.user,
        )
        with self.assertRaises(DatabaseError):
            with transaction.atomic():
                EvidenceLink.objects.create(
                    evidence_asset=asset,
                    target_type="unresolved_scope_assertion",
                    target_record_id=uuid.uuid4(),
                    target_revision_id=self.revision.revision_id,
                    purpose=EvidenceLink.PURPOSE_SUPPORTS,
                    created_by=self.user,
                )

    def test_postgresql_rejects_cross_project_wp03_evidence_asset(self):
        if connection.vendor != "postgresql":
            self.skipTest("Direct integrity trigger test requires PostgreSQL.")
        assertion = self.create_assertion()
        asset = EvidenceAsset.objects.create(
            project_id=uuid.uuid4(),
            file=SimpleUploadedFile("cross-project.txt", b"evidence", content_type="text/plain"),
            file_name="cross-project.txt",
            media_type="text/plain",
            file_size=8,
            content_hash="f" * 64,
            uploaded_by=self.user,
        )
        with self.assertRaises(DatabaseError):
            with transaction.atomic():
                EvidenceLink.objects.create(
                    evidence_asset=asset,
                    target_type="unresolved_scope_assertion",
                    target_record_id=assertion.assertion_id,
                    target_revision_id=self.revision.revision_id,
                    purpose=EvidenceLink.PURPOSE_SUPPORTS,
                    created_by=self.user,
                )

    def test_postgresql_update_and_delete_are_blocked_for_all_wp03_tables(self):
        if connection.vendor != "postgresql":
            self.skipTest("Direct integrity trigger test requires PostgreSQL.")
        scope = self.create_scope()
        assertion = self.create_assertion()
        mapping = self.create_mapping(scope)
        resolution = self.create_resolution(assertion)
        correction = ApprovalAuthorityScopeSourceMappingCorrection.objects.create(
            project_id=self.project,
            mapping=mapping,
            correction_sequence=1,
            corrected_mapping_reason="Corrected mapping rationale.",
            corrected_source_reference="ILLUSTRATIVE: corrected source",
            correction_reason="ILLUSTRATIVE: correction basis",
            actor=self.user,
            actor_kind="individual",
            actor_display_name=self.user.get_username(),
            occurred_at=timezone.now(),
            time_quality="exact",
        )
        mutations = [
            (ApprovalAuthorityScope.objects.filter(pk=scope.pk), {"typed_value": "CHANGED"}),
            (UnresolvedScopeAssertion.objects.filter(pk=assertion.pk), {"reason": "CHANGED"}),
            (UnresolvedScopeAssertionResolution.objects.filter(pk=resolution.pk), {"reason": "CHANGED"}),
            (ApprovalAuthorityScopeSourceMapping.objects.filter(pk=mapping.pk), {"mapping_reason": "CHANGED"}),
            (ApprovalAuthorityScopeSourceMappingCorrection.objects.filter(pk=correction.pk), {"correction_reason": "CHANGED"}),
        ]
        for queryset, values in mutations:
            with self.subTest(operation="update", model=queryset.model.__name__):
                with self.assertRaises(DatabaseError):
                    with transaction.atomic():
                        queryset.update(**values)
        deletions = [
            ("history_approvalauthorityscope", "scope_id", scope.pk),
            ("history_unresolvedscopeassertion", "assertion_id", assertion.pk),
            ("history_unresolvedscopeassertionresolution", "resolution_id", resolution.pk),
            ("history_approvalauthorityscopesourcemapping", "mapping_id", mapping.pk),
            ("history_approvalauthorityscopesourcemappingcorrection", "correction_id", correction.pk),
        ]
        for table, primary_key, record_id in deletions:
            with self.subTest(operation="delete", table=table):
                with self.assertRaises(DatabaseError):
                    with transaction.atomic():
                        with connection.cursor() as cursor:
                            cursor.execute(
                                f"DELETE FROM {table} WHERE {primary_key} = %s",
                                [record_id],
                            )


    def test_unresolved_assertion_blocker_state_is_derived_from_latest_disposition(self):
        assertion = self.create_assertion()
        self.assertTrue(assertion.is_blocking_unresolved_assertion)
        self.assertEqual(assertion.current_materiality_outcome, "unassessed")
        record_typed_scope_resolution(
            assertion,
            scope_data={
                "dimension_code": "work_package",
                "typed_value": "N1-DRAIN",
                "comparison_operator": "eq",
                "created_by": self.user,
            },
            mapping_data={
                "mapping_reason": "The exact source pointer supports the typed scope.",
                "source_reference": "ILLUSTRATIVE: source clause 4.1",
                "created_by": self.user,
            },
            resolution_data={
                "materiality_outcome": "not_applicable",
                "reason": "The source assertion has been represented as typed scope.",
                "source_reference": "ILLUSTRATIVE: resolution record",
                "actor": self.user,
                "actor_kind": "individual",
                "actor_display_name": self.user.get_username(),
                "occurred_at": timezone.now(),
                "time_quality": "exact",
            },
        )
        self.assertFalse(assertion.is_blocking_unresolved_assertion)
        self.assertEqual(assertion.current_materiality_outcome, "not_applicable")

    def test_mapping_correction_latest_record_defines_effective_metadata(self):
        scope = self.create_scope()
        mapping = self.create_mapping(scope)
        self.assertEqual(mapping.effective_mapping_reason, mapping.mapping_reason)
        correction = correct_scope_mapping_metadata(
            mapping,
            correction_data={
                "corrected_mapping_reason": "Latest corrected rationale.",
                "corrected_source_reference": "ILLUSTRATIVE: latest source",
                "correction_reason": "The source explanation was clarified.",
                "actor": self.user,
                "actor_kind": "individual",
                "actor_display_name": self.user.get_username(),
                "occurred_at": timezone.now(),
                "time_quality": "exact",
            },
        )
        self.assertEqual(mapping.effective_mapping_reason, correction.corrected_mapping_reason)
        self.assertEqual(mapping.effective_source_reference, correction.corrected_source_reference)


    def test_typed_scope_service_rolls_back_scope_and_mapping_if_resolution_fails(self):
        assertion = self.create_assertion()
        before_scope = ApprovalAuthorityScope.objects.count()
        before_mapping = ApprovalAuthorityScopeSourceMapping.objects.count()
        before_resolution = UnresolvedScopeAssertionResolution.objects.count()
        with self.assertRaises(ValidationError):
            record_typed_scope_resolution(
                assertion,
                scope_data={
                    "dimension_code": "work_package",
                    "typed_value": "N1-DRAIN",
                    "comparison_operator": "eq",
                    "created_by": self.user,
                },
                mapping_data={
                    "mapping_reason": "The source pointer supports this typed scope.",
                    "source_reference": "ILLUSTRATIVE: source clause",
                    "created_by": self.user,
                },
                resolution_data={
                    "materiality_outcome": "not_applicable",
                    "reason": "ILLUSTRATIVE: invalid because actor attribution is missing",
                    "source_reference": "ILLUSTRATIVE: resolution",
                    "actor_kind": "individual",
                    "occurred_at": timezone.now(),
                    "time_quality": "exact",
                },
            )
        self.assertEqual(ApprovalAuthorityScope.objects.count(), before_scope)
        self.assertEqual(ApprovalAuthorityScopeSourceMapping.objects.count(), before_mapping)
        self.assertEqual(UnresolvedScopeAssertionResolution.objects.count(), before_resolution)

    def test_non_typed_resolution_service_appends_controlled_disposition(self):
        assertion = self.create_assertion()
        resolution = record_non_typed_scope_resolution(
            assertion,
            disposition_code=UnresolvedScopeAssertionResolution.DISPOSITION_NOT_SCOPE,
            resolution_data={
                "materiality_outcome": "not_applicable",
                "reason": "The source confirms this wording is not an operative scope condition.",
                "source_reference": "ILLUSTRATIVE: source clarification",
                "actor": self.user,
                "actor_kind": "individual",
                "actor_display_name": self.user.get_username(),
                "occurred_at": timezone.now(),
                "time_quality": "exact",
            },
        )
        self.assertEqual(resolution.resulting_scope_id, None)
        self.assertFalse(assertion.is_blocking_unresolved_assertion)


    def test_evidence_links_support_assertion_resolution_and_mapping_targets(self):
        assertion = self.create_assertion()
        scope = self.create_scope()
        mapping = self.create_mapping(scope)
        resolution = record_non_typed_scope_resolution(
            assertion,
            disposition_code=UnresolvedScopeAssertionResolution.DISPOSITION_UNRESOLVED,
            resolution_data={
                "materiality_outcome": "unassessed",
                "reason": "The assertion remains unresolved.",
                "source_reference": "ILLUSTRATIVE: review record",
                "actor": self.user,
                "actor_kind": "individual",
                "actor_display_name": self.user.get_username(),
                "occurred_at": timezone.now(),
                "time_quality": "exact",
            },
        )
        asset = EvidenceAsset.objects.create(
            project_id=self.project,
            file=SimpleUploadedFile("multi-target-evidence.txt", b"evidence", content_type="text/plain"),
            file_name="multi-target-evidence.txt",
            media_type="text/plain",
            file_size=8,
            content_hash="g" * 64,
            uploaded_by=self.user,
        )
        targets = [
            ("unresolved_scope_assertion", assertion.assertion_id),
            ("unresolved_scope_assertion_resolution", resolution.resolution_id),
            ("approval_authority_scope_source_mapping", mapping.mapping_id),
        ]
        links = []
        for target_type, target_id in targets:
            links.append(create_evidence_link(
                evidence_asset=asset,
                target_type=target_type,
                target_record_id=target_id,
                target_revision_id=self.revision.revision_id,
                purpose=EvidenceLink.PURPOSE_SUPPORTS,
                created_by=self.user,
            ))
        self.assertEqual(len(links), 3)



    def _assert_ta_database_error_sqlstate(self, error, expected_sqlstate="P0001"):
        current = error
        actual_sqlstate = None
        for _ in range(4):
            if current is None:
                break
            actual_sqlstate = getattr(current, "sqlstate", None)
            if actual_sqlstate:
                break
            current = getattr(current, "__cause__", None)
        self.assertEqual(actual_sqlstate, expected_sqlstate)

    # WP03 technical-acceptance remediation: TA-B01 / HARM-03.
    # WP03 deliberately has no evaluator. These tests verify the actual
    # persistence boundary and ensure absent information creates no typed
    # scope record or positive unrestricted-scope representation.

    def test_ta_b01_null_schema_pin_and_unresolved_only_revision_are_not_unrestricted(self):
        revision = ApprovalAuthorityRevision.objects.create(
            authority=self.authority,
            project_id=self.project,
            revision_label="TA-B01-NULL-PIN",
            permitted_action={"code": "approve_work"},
            matter_conditions={},
            subject_conditions={},
            limits_conditions={},
            issuer_name="ILLUSTRATIVE: Director",
            external_instrument_identity="ILLUSTRATIVE: TA-B01-NULL-PIN",
            source_reference="ILLUSTRATIVE: source instrument",
            source_location={"page": 1},
            created_by=self.user,
        )
        assertion = self.create_assertion(
            project_id=self.project,
            revision=revision,
            source_field_name="matter_conditions",
            source_json_pointer="",
            original_wording="ILLUSTRATIVE: empty matter conditions object",
        )
        self.assertIsNone(revision.scope_schema_version_id)
        self.assertEqual(revision.typed_scopes.count(), 0)
        self.assertTrue(assertion.is_blocking_unresolved_assertion)
        self.assertEqual(assertion.current_materiality_outcome, "unassessed")

    def test_ta_b01_empty_typed_scope_collection_does_not_create_unrestricted_scope(self):
        self.assertIsNotNone(self.revision.scope_schema_version_id)
        self.assertEqual(self.revision.typed_scopes.count(), 0)
        self.assertFalse(
            ApprovalAuthorityScope.objects.filter(revision=self.revision).exists()
        )
        self.assertEqual(
            self.schema.definition["dimensions"],
            [
                {"code": "work_package", "value_type": "string", "operators": ["eq", "in"]},
                {"code": "cost_limit", "value_type": "decimal", "operators": ["lte"], "precision": 8, "scale": 2},
            ],
        )

    def test_ta_b01_empty_wp02_condition_objects_do_not_create_unrestricted_scope(self):
        revision = ApprovalAuthorityRevision.objects.create(
            authority=self.authority,
            project_id=self.project,
            revision_label="TA-B01-EMPTY-WP02-CONDITIONS",
            permitted_action={"code": "approve_work"},
            matter_conditions={},
            subject_conditions={},
            limits_conditions={},
            issuer_name="ILLUSTRATIVE: Director",
            external_instrument_identity="ILLUSTRATIVE: TA-B01-EMPTY-WP02-CONDITIONS",
            source_reference="ILLUSTRATIVE: source instrument",
            source_location={"page": 2},
            scope_schema_version=self.schema,
            created_by=self.user,
        )
        assertion = self.create_assertion(
            project_id=self.project,
            revision=revision,
            source_field_name="matter_conditions",
            source_json_pointer="",
            original_wording="ILLUSTRATIVE: empty matter conditions object",
        )
        revision.refresh_from_db()
        self.assertEqual(revision.matter_conditions, {})
        self.assertEqual(revision.subject_conditions, {})
        self.assertEqual(revision.limits_conditions, {})
        self.assertEqual(revision.typed_scopes.count(), 0)
        self.assertTrue(assertion.is_blocking_unresolved_assertion)
        self.assertEqual(assertion.current_materiality_outcome, "unassessed")

    # WP03 technical-acceptance remediation: TA-B02 / HARM-09.
    def test_ta_b02_original_source_pointer_remains_bound_after_later_revision_and_schema(self):
        scope = self.create_scope()
        mapping = self.create_mapping(scope, source_json_pointer="/code")
        original_revision_id = self.revision.revision_id
        original_schema_id = self.revision.scope_schema_version_id
        original_value = resolve_scope_json_pointer(
            self.revision.permitted_action, mapping.source_json_pointer
        )
        self.assertEqual(original_value, "approve_work")

        newer_schema = ScopeSchemaVersion.objects.create(
            project_id=self.project,
            schema_id=self.schema.schema_id,
            schema_code=self.schema.schema_code,
            version_label="2.0",
            definition=self.schema.definition,
            comparison_semantics_version="2",
            source_reference="ILLUSTRATIVE: later schema version",
            created_by=self.user,
        )
        later_revision = ApprovalAuthorityRevision.objects.create(
            authority=self.authority,
            project_id=self.project,
            revision_label="2",
            predecessor=self.revision,
            correction_reason="ILLUSTRATIVE: later source instrument revision",
            permitted_action={"code": "approve_work_replaced", "area": "N2"},
            matter_conditions={"clause": "9.1"},
            subject_conditions={"subject": "replacement contractor"},
            limits_conditions={"limit": "ILLUSTRATIVE: revised"},
            issuer_name="ILLUSTRATIVE: Director",
            external_instrument_identity="ILLUSTRATIVE: INSTRUMENT-02",
            source_reference="ILLUSTRATIVE: later grant source",
            source_location={"page": 3, "clause": "9.1"},
            scope_schema_version=newer_schema,
            created_by=self.user,
        )

        self.revision.refresh_from_db()
        mapping.refresh_from_db()
        later_revision.refresh_from_db()
        repeated_value = resolve_scope_json_pointer(
            self.revision.permitted_action, mapping.source_json_pointer
        )
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT c503_wp03_resolve_json_pointer(permitted_action, %s)
                FROM history_approvalauthorityrevision
                WHERE revision_id = %s
                """,
                [mapping.source_json_pointer, original_revision_id],
            )
            database_repeated_value = cursor.fetchone()[0]
            cursor.execute(
                """
                SELECT c503_wp03_resolve_json_pointer(permitted_action, %s)
                FROM history_approvalauthorityrevision
                WHERE revision_id = %s
                """,
                [mapping.source_json_pointer, later_revision.revision_id],
            )
            database_later_value = cursor.fetchone()[0]

        import json
        self.assertEqual(json.loads(database_repeated_value), "approve_work")
        self.assertEqual(json.loads(database_later_value), "approve_work_replaced")
        scope.refresh_from_db()
        self.assertEqual(scope.revision_id, original_revision_id)
        self.assertEqual(scope.schema_version_id, original_schema_id)
        self.assertEqual(scope.dimension_code, "work_package")
        self.assertEqual(scope.typed_value, "N1-DRAIN")
        self.assertEqual(scope.comparison_operator, "eq")
        self.assertEqual(mapping.revision_id, original_revision_id)
        self.assertEqual(self.revision.revision_id, original_revision_id)
        self.assertEqual(self.revision.scope_schema_version_id, original_schema_id)
        self.assertEqual(mapping.source_field_name, "permitted_action")
        self.assertEqual(mapping.source_json_pointer, "/code")
        self.assertEqual(repeated_value, "approve_work")
        self.assertEqual(
            resolve_scope_json_pointer(later_revision.permitted_action, mapping.source_json_pointer),
            "approve_work_replaced",
        )
        self.assertNotEqual(repeated_value, "approve_work_replaced")

    # WP03 technical-acceptance remediation: TA-B03 / TECH-01 T31-A–T31-G.
    def test_t31_a_direct_postgresql_update_of_comparison_semantics_version_is_rejected(self):
        if connection.vendor != "postgresql":
            self.skipTest("T31-A requires direct PostgreSQL verification.")
        before = ScopeSchemaVersion.objects.get(pk=self.schema.version_id)
        with self.assertRaises(DatabaseError) as raised:
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute(
                        "UPDATE history_scopeschemaversion SET comparison_semantics_version = %s WHERE version_id = %s",
                        ["TA-B03-ALTERED", self.schema.version_id],
                    )
        self._assert_ta_database_error_sqlstate(raised.exception)
        self.assertIn("grant foundation records are immutable", str(raised.exception))
        after = ScopeSchemaVersion.objects.get(pk=self.schema.version_id)
        self.assertEqual(after.comparison_semantics_version, before.comparison_semantics_version)

    def test_t31_b_direct_postgresql_update_of_schema_definition_is_rejected(self):
        if connection.vendor != "postgresql":
            self.skipTest("T31-B requires direct PostgreSQL verification.")
        import json
        before = ScopeSchemaVersion.objects.get(pk=self.schema.version_id)
        with self.assertRaises(DatabaseError) as raised:
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute(
                        "UPDATE history_scopeschemaversion SET definition = %s::jsonb WHERE version_id = %s",
                        [json.dumps({"dimensions": [{"code": "altered", "value_type": "string", "operators": ["eq"]}]}), self.schema.version_id],
                    )
        self._assert_ta_database_error_sqlstate(raised.exception)
        self.assertIn("grant foundation records are immutable", str(raised.exception))
        after = ScopeSchemaVersion.objects.get(pk=self.schema.version_id)
        self.assertEqual(after.definition, before.definition)
        self.assertEqual(after.canonical_sha256, before.canonical_sha256)

    def test_t31_c_direct_postgresql_delete_of_registered_unreferenced_schema_is_rejected(self):
        if connection.vendor != "postgresql":
            self.skipTest("T31-C requires direct PostgreSQL verification.")
        schema = ScopeSchemaVersion.objects.create(
            project_id=self.project,
            schema_code="AUTH_SCOPE_DELETE_TEST",
            version_label="1.0",
            definition=self.schema.definition,
            comparison_semantics_version="1",
            source_reference="ILLUSTRATIVE: unreferenced registered schema for T31-C",
            created_by=self.user,
        )
        with self.assertRaises(DatabaseError) as raised:
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute(
                        "DELETE FROM history_scopeschemaversion WHERE version_id = %s",
                        [schema.version_id],
                    )
        self._assert_ta_database_error_sqlstate(raised.exception)
        self.assertIn("grant foundation records are immutable", str(raised.exception))
        self.assertTrue(ScopeSchemaVersion.objects.filter(pk=schema.version_id).exists())

    def test_t31_d_canonical_sha256_covers_definition_only(self):
        import hashlib
        import json
        schema = ScopeSchemaVersion.objects.get(pk=self.schema.version_id)
        independently_computed = hashlib.sha256(
            json.dumps(
                schema.definition,
                sort_keys=True,
                separators=(",", ":"),
                ensure_ascii=False,
            ).encode("utf-8")
        ).hexdigest()
        self.assertEqual(schema.canonical_sha256, independently_computed)
        self.assertEqual(schema.comparison_semantics_version, "1")

    def test_t31_e_newer_schema_does_not_repin_existing_revision_or_scope(self):
        scope = self.create_scope()
        original_schema_id = self.schema.version_id
        original_revision_pin = self.revision.scope_schema_version_id
        newer_schema = ScopeSchemaVersion.objects.create(
            project_id=self.project,
            schema_id=self.schema.schema_id,
            schema_code=self.schema.schema_code,
            version_label="2.0",
            definition=self.schema.definition,
            comparison_semantics_version="2",
            source_reference="ILLUSTRATIVE: newer schema for T31-E",
            created_by=self.user,
        )
        self.revision.refresh_from_db()
        scope.refresh_from_db()
        self.assertNotEqual(newer_schema.version_id, original_schema_id)
        self.assertEqual(self.revision.scope_schema_version_id, original_revision_pin)
        self.assertEqual(self.revision.scope_schema_version_id, original_schema_id)
        self.assertEqual(scope.schema_version_id, original_schema_id)
        self.assertNotEqual(scope.schema_version_id, newer_schema.version_id)

    def test_t31_f_exact_pinned_schema_identity_definition_semantics_and_digest_are_retrievable(self):
        pinned_id = self.revision.scope_schema_version_id
        retrieved = ScopeSchemaVersion.objects.get(version_id=pinned_id)
        self.assertEqual(retrieved.version_id, self.schema.version_id)
        self.assertEqual(retrieved.definition, self.schema.definition)
        self.assertEqual(retrieved.comparison_semantics_version, self.schema.comparison_semantics_version)
        self.assertEqual(retrieved.canonical_sha256, self.schema.canonical_sha256)

    def test_t31_g_direct_postgresql_update_of_grant_revision_schema_pin_is_rejected(self):
        if connection.vendor != "postgresql":
            self.skipTest("T31-G requires direct PostgreSQL verification.")
        newer_schema = ScopeSchemaVersion.objects.create(
            project_id=self.project,
            schema_id=self.schema.schema_id,
            schema_code=self.schema.schema_code,
            version_label="2.0",
            definition=self.schema.definition,
            comparison_semantics_version="2",
            source_reference="ILLUSTRATIVE: alternate schema for T31-G",
            created_by=self.user,
        )
        before = ApprovalAuthorityRevision.objects.get(pk=self.revision.revision_id)
        with self.assertRaises(DatabaseError) as raised:
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute(
                        "UPDATE history_approvalauthorityrevision SET scope_schema_version_id = %s WHERE revision_id = %s",
                        [newer_schema.version_id, self.revision.revision_id],
                    )
        self._assert_ta_database_error_sqlstate(raised.exception)
        self.assertIn("grant foundation records are immutable", str(raised.exception))
        after = ApprovalAuthorityRevision.objects.get(pk=self.revision.revision_id)
        self.assertEqual(after.scope_schema_version_id, before.scope_schema_version_id)
        self.assertEqual(after.scope_schema_version_id, self.schema.version_id)
# Additional WP03-T03/T05/T07 verification identified during TA-B05 review.
    def test_wp03_t03_postgresql_rejects_typed_scope_when_parent_schema_pin_is_null(self):
        if connection.vendor != "postgresql":
            self.skipTest("T03 direct database integrity test requires PostgreSQL.")
        import json
        revision = ApprovalAuthorityRevision.objects.create(
            authority=self.authority,
            project_id=self.project,
            revision_label="T03-NULL-PIN",
            permitted_action={"code": "approve_work"},
            matter_conditions={},
            subject_conditions={},
            limits_conditions={},
            issuer_name="ILLUSTRATIVE: Director",
            external_instrument_identity="ILLUSTRATIVE: T03-NULL-PIN",
            source_reference="ILLUSTRATIVE: source instrument",
            source_location={"page": 1},
            created_by=self.user,
        )
        self.assertIsNone(revision.scope_schema_version_id)
        with self.assertRaises(DatabaseError) as raised:
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        INSERT INTO history_approvalauthorityscope
                        (scope_id, project_id, dimension_code, typed_value, comparison_operator,
                         subject_reference, source_wording, occurred_at, recorded_at,
                         creator_identity_id, creator_account_binding_id, creator_binding_status_event_id,
                         creator_attribution_status, created_by_id, revision_id, schema_version_id)
                        VALUES (%s,%s,%s,%s::jsonb,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                        """,
                        [
                            uuid.uuid4(), self.project, "work_package", json.dumps("N1-DRAIN"), "eq",
                            "", "", None, timezone.now(), None, None, None, "account_only_unverified",
                            self.user.pk, revision.revision_id, self.schema.version_id,
                        ],
                    )
        self._assert_ta_database_error_sqlstate(raised.exception)
        self.assertFalse(
            ApprovalAuthorityScope.objects.filter(revision=revision).exists()
        )

    def test_wp03_t05_unknown_dimension_code_is_rejected_by_pinned_schema(self):
        with self.assertRaises(ValidationError):
            self.create_scope(dimension_code="not_in_pinned_schema")

    def test_wp03_t07_operator_not_permitted_by_pinned_schema_is_rejected(self):
        with self.assertRaises(ValidationError):
            self.create_scope(comparison_operator="gte")
    def test_wp03_t10_non_typed_resolution_preserves_original_assertion_provenance(self):
        assertion = self.create_assertion(
            source_field_name="matter_conditions",
            source_json_pointer="",
            original_wording="ILLUSTRATIVE: original source wording",
            reason="ILLUSTRATIVE: original unresolved reason",
            source_reference="ILLUSTRATIVE: instrument page 4, clause 4.1",
        )
        original = {
            "revision_id": assertion.revision_id,
            "source_field_name": assertion.source_field_name,
            "source_json_pointer": assertion.source_json_pointer,
            "original_wording": assertion.original_wording,
            "reason": assertion.reason,
            "source_reference": assertion.source_reference,
        }
        record_non_typed_scope_resolution(
            assertion,
            disposition_code=UnresolvedScopeAssertionResolution.DISPOSITION_UNRESOLVED,
            resolution_data={
                "materiality_outcome": UnresolvedScopeAssertionResolution.MATERIALITY_UNASSESSED,
                "reason": "The source meaning remains unresolved after review.",
                "source_reference": "ILLUSTRATIVE: separate review record",
                "actor": self.user,
                "actor_kind": "individual",
                "actor_display_name": self.user.get_username(),
                "occurred_at": timezone.now(),
                "time_quality": "exact",
            },
        )
        assertion.refresh_from_db()
        self.assertEqual(
            {
                "revision_id": assertion.revision_id,
                "source_field_name": assertion.source_field_name,
                "source_json_pointer": assertion.source_json_pointer,
                "original_wording": assertion.original_wording,
                "reason": assertion.reason,
                "source_reference": assertion.source_reference,
            },
            original,
        )
        self.assertEqual(assertion.resolutions.count(), 1)

