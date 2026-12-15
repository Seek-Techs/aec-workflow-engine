"""Transactional write services for C503-WP03 grant-scope history."""

from django.core.exceptions import ValidationError
from django.db import transaction

from .grants import (
    ApprovalAuthorityScope,
    ApprovalAuthorityScopeSourceMapping,
    ApprovalAuthorityScopeSourceMappingCorrection,
    UnresolvedScopeAssertion,
    UnresolvedScopeAssertionResolution,
)


@transaction.atomic
def record_typed_scope_resolution(
    assertion,
    *,
    scope_data,
    mapping_data,
    resolution_data,
):
    """Atomically create typed scope, its source edge and its assertion resolution."""
    locked_assertion = (
        UnresolvedScopeAssertion.objects.select_for_update()
        .select_related("revision")
        .get(pk=assertion.pk)
    )
    if locked_assertion.revision.scope_schema_version_id is None:
        raise ValidationError("A typed-scope resolution requires the exact schema pin on the parent revision.")

    scope_values = dict(scope_data)
    for reserved in {"project_id", "revision", "schema_version"}:
        if reserved in scope_values:
            raise ValidationError(f"{reserved} is assigned by the transactional WP03 service.")
    scope = ApprovalAuthorityScope.objects.create(
        project_id=locked_assertion.project_id,
        revision=locked_assertion.revision,
        schema_version=locked_assertion.revision.scope_schema_version,
        **scope_values,
    )

    mapping_values = dict(mapping_data)
    for reserved in {
        "project_id", "revision", "source_field_name", "source_json_pointer",
        "target_scope", "supersedes_mapping",
    }:
        if reserved in mapping_values:
            raise ValidationError(f"{reserved} is assigned by the transactional WP03 service.")
    mapping = ApprovalAuthorityScopeSourceMapping.objects.create(
        project_id=locked_assertion.project_id,
        revision=locked_assertion.revision,
        source_field_name=locked_assertion.source_field_name,
        source_json_pointer=locked_assertion.source_json_pointer,
        target_scope=scope,
        **mapping_values,
    )

    latest = locked_assertion.resolutions.order_by("-sequence_no").first()
    resolution_values = dict(resolution_data)
    for reserved in {
        "project_id", "assertion", "sequence_no", "supersedes_resolution",
        "disposition_code", "resulting_scope",
    }:
        if reserved in resolution_values:
            raise ValidationError(f"{reserved} is assigned by the transactional WP03 service.")
    resolution = UnresolvedScopeAssertionResolution.objects.create(
        project_id=locked_assertion.project_id,
        assertion=locked_assertion,
        sequence_no=1 if latest is None else latest.sequence_no + 1,
        supersedes_resolution=latest,
        disposition_code=UnresolvedScopeAssertionResolution.DISPOSITION_TYPED,
        resulting_scope=scope,
        **resolution_values,
    )
    return scope, mapping, resolution


@transaction.atomic
def record_non_typed_scope_resolution(assertion, *, disposition_code, resolution_data):
    """Append a controlled non-typed disposition without creating operative scope."""
    if disposition_code not in {
        UnresolvedScopeAssertionResolution.DISPOSITION_NOT_SCOPE,
        UnresolvedScopeAssertionResolution.DISPOSITION_WITHDRAWN,
        UnresolvedScopeAssertionResolution.DISPOSITION_UNRESOLVED,
    }:
        raise ValidationError("This service accepts only non-typed resolution dispositions.")
    locked_assertion = UnresolvedScopeAssertion.objects.select_for_update().get(pk=assertion.pk)
    latest = locked_assertion.resolutions.order_by("-sequence_no").first()
    values = dict(resolution_data)
    for reserved in {
        "project_id", "assertion", "sequence_no", "supersedes_resolution",
        "disposition_code", "resulting_scope",
    }:
        if reserved in values:
            raise ValidationError(f"{reserved} is assigned by the transactional WP03 service.")
    return UnresolvedScopeAssertionResolution.objects.create(
        project_id=locked_assertion.project_id,
        assertion=locked_assertion,
        sequence_no=1 if latest is None else latest.sequence_no + 1,
        supersedes_resolution=latest,
        disposition_code=disposition_code,
        resulting_scope=None,
        **values,
    )


@transaction.atomic
def correct_scope_mapping_metadata(mapping, *, correction_data):
    """Append a same-edge-key mapping metadata correction."""
    locked_mapping = ApprovalAuthorityScopeSourceMapping.objects.select_for_update().get(pk=mapping.pk)
    latest = locked_mapping.metadata_corrections.order_by("-correction_sequence").first()
    values = dict(correction_data)
    for reserved in {"project_id", "mapping", "correction_sequence"}:
        if reserved in values:
            raise ValidationError(f"{reserved} is assigned by the transactional WP03 service.")
    return ApprovalAuthorityScopeSourceMappingCorrection.objects.create(
        project_id=locked_mapping.project_id,
        mapping=locked_mapping,
        correction_sequence=1 if latest is None else latest.correction_sequence + 1,
        **values,
    )
