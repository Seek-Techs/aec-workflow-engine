import uuid

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


FORWARD_SQL = r"""
CREATE OR REPLACE FUNCTION c503_wp03_resolve_json_pointer(root_value jsonb, pointer text)
RETURNS jsonb AS $c503$
DECLARE
    current_value jsonb := root_value;
    remaining text;
    raw_token text;
    decoded_token text;
    slash_position integer;
    token_position integer;
    token_length integer;
    array_index numeric;
    last_token boolean;
BEGIN
    IF pointer IS NULL THEN
        RAISE EXCEPTION 'A non-NULL RFC 6901 JSON Pointer is required';
    END IF;
    IF pointer = '' THEN
        RETURN root_value;
    END IF;
    IF left(pointer, 1) <> '/' THEN
        RAISE EXCEPTION 'A non-empty RFC 6901 JSON Pointer must begin with /';
    END IF;

    remaining := substr(pointer, 2);
    LOOP
        slash_position := strpos(remaining, '/');
        IF slash_position = 0 THEN
            raw_token := remaining;
            last_token := TRUE;
        ELSE
            raw_token := substr(remaining, 1, slash_position - 1);
            remaining := substr(remaining, slash_position + 1);
            last_token := FALSE;
        END IF;

        decoded_token := '';
        token_position := 1;
        token_length := length(raw_token);
        WHILE token_position <= token_length LOOP
            IF substr(raw_token, token_position, 1) = '~' THEN
                IF token_position = token_length THEN
                    RAISE EXCEPTION 'Invalid RFC 6901 escape token';
                END IF;
                IF substr(raw_token, token_position + 1, 1) = '0' THEN
                    decoded_token := decoded_token || '~';
                ELSIF substr(raw_token, token_position + 1, 1) = '1' THEN
                    decoded_token := decoded_token || '/';
                ELSE
                    RAISE EXCEPTION 'Invalid RFC 6901 escape token';
                END IF;
                token_position := token_position + 2;
            ELSE
                decoded_token := decoded_token || substr(raw_token, token_position, 1);
                token_position := token_position + 1;
            END IF;
        END LOOP;

        CASE jsonb_typeof(current_value)
            WHEN 'object' THEN
                IF NOT (current_value ? decoded_token) THEN
                    RAISE EXCEPTION 'RFC 6901 object member does not exist';
                END IF;
                current_value := current_value -> decoded_token;
            WHEN 'array' THEN
                IF decoded_token !~ '^(0|[1-9][0-9]*)$' THEN
                    RAISE EXCEPTION 'RFC 6901 array index is not canonical';
                END IF;
                array_index := decoded_token::numeric;
                IF array_index >= jsonb_array_length(current_value) THEN
                    RAISE EXCEPTION 'RFC 6901 array index is out of range';
                END IF;
                current_value := current_value -> array_index::integer;
            ELSE
                RAISE EXCEPTION 'RFC 6901 pointer cannot traverse a scalar';
        END CASE;

        EXIT WHEN last_token;
    END LOOP;
    RETURN current_value;
END;
$c503$ LANGUAGE plpgsql IMMUTABLE STRICT;


CREATE OR REPLACE FUNCTION c503_wp03_validate_source_pointer(
    selected_revision uuid, selected_field text, selected_pointer text
) RETURNS void AS $c503$
DECLARE source_value jsonb;
BEGIN
    IF selected_field NOT IN ('permitted_action', 'matter_conditions', 'subject_conditions', 'limits_conditions') THEN
        RAISE EXCEPTION 'Unsupported WP02 source field';
    END IF;
    SELECT CASE selected_field
        WHEN 'permitted_action' THEN permitted_action
        WHEN 'matter_conditions' THEN matter_conditions
        WHEN 'subject_conditions' THEN subject_conditions
        WHEN 'limits_conditions' THEN limits_conditions
    END
    INTO source_value
    FROM history_approvalauthorityrevision
    WHERE revision_id = selected_revision;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Grant revision for source pointer was not found';
    END IF;
    PERFORM c503_wp03_resolve_json_pointer(source_value, selected_pointer);
END;
$c503$ LANGUAGE plpgsql;


CREATE OR REPLACE FUNCTION c503_wp03_scope_guard() RETURNS trigger AS $c503$
DECLARE
    revision_project uuid;
    pinned_schema uuid;
    schema_project uuid;
    schema_definition jsonb;
    selected_dimension jsonb;
    selected_type text;
    value_text text;
    max_precision integer;
    max_scale integer;
    actual_precision integer;
    actual_scale integer;
    significant_digits text;
BEGIN
    SELECT project_id, scope_schema_version_id
      INTO revision_project, pinned_schema
      FROM history_approvalauthorityrevision WHERE revision_id = NEW.revision_id;
    IF NOT FOUND OR revision_project <> NEW.project_id THEN
        RAISE EXCEPTION 'Typed scope and parent grant revision must share a project';
    END IF;
    SELECT project_id, definition INTO schema_project, schema_definition
      FROM history_scopeschemaversion WHERE version_id = NEW.schema_version_id;
    IF NOT FOUND OR schema_project <> NEW.project_id THEN
        RAISE EXCEPTION 'Typed scope and schema version must share a project';
    END IF;
    IF pinned_schema IS NULL OR pinned_schema <> NEW.schema_version_id THEN
        RAISE EXCEPTION 'Typed scope must use the exact schema version pinned to its parent revision';
    END IF;

    SELECT dimension_item.value INTO selected_dimension
      FROM jsonb_array_elements(schema_definition -> 'dimensions') AS dimension_item(value)
      WHERE dimension_item.value ->> 'code' = NEW.dimension_code;
    IF selected_dimension IS NULL THEN
        RAISE EXCEPTION 'Typed scope dimension is not declared by the pinned schema';
    END IF;
    IF NOT COALESCE((selected_dimension -> 'operators') ? NEW.comparison_operator, FALSE) THEN
        RAISE EXCEPTION 'Typed scope operator is not permitted by the pinned dimension';
    END IF;

    selected_type := selected_dimension ->> 'value_type';
    value_text := NEW.typed_value #>> '{}';
    IF selected_type = 'string' AND jsonb_typeof(NEW.typed_value) <> 'string' THEN
        RAISE EXCEPTION 'Typed scope value must be a JSON string';
    ELSIF selected_type = 'integer' AND
          (jsonb_typeof(NEW.typed_value) <> 'number' OR NEW.typed_value::text !~ '^-?(0|[1-9][0-9]*)$') THEN
        RAISE EXCEPTION 'Typed scope value must be an integer';
    ELSIF selected_type = 'decimal' THEN
        IF jsonb_typeof(NEW.typed_value) <> 'string'
           OR value_text !~ '^-?(0|[1-9][0-9]*)(\.[0-9]*[1-9])?$'
           OR value_text = '-0' THEN
            RAISE EXCEPTION 'Decimal typed scope values must be canonical base-10 JSON strings';
        END IF;
        max_precision := NULLIF(selected_dimension ->> 'precision', '')::integer;
        max_scale := NULLIF(selected_dimension ->> 'scale', '')::integer;
        significant_digits := ltrim(regexp_replace(value_text, '[^0-9]', '', 'g'), '0');
        actual_precision := CASE WHEN significant_digits = '' THEN 1 ELSE length(significant_digits) END;
        actual_scale := CASE WHEN strpos(value_text, '.') = 0 THEN 0 ELSE length(split_part(value_text, '.', 2)) END;
        IF max_precision IS NOT NULL AND actual_precision > max_precision THEN
            RAISE EXCEPTION 'Decimal typed scope value exceeds pinned schema precision';
        END IF;
        IF max_scale IS NOT NULL AND actual_scale > max_scale THEN
            RAISE EXCEPTION 'Decimal typed scope value exceeds pinned schema scale';
        END IF;
    ELSIF selected_type IN ('date', 'datetime', 'uuid') AND jsonb_typeof(NEW.typed_value) <> 'string' THEN
        RAISE EXCEPTION 'Typed scope value must be a JSON string for this schema type';
    END IF;
    IF COALESCE((selected_dimension ->> 'subject_reference_required')::boolean, FALSE)
       AND COALESCE(NEW.subject_reference, '') = '' THEN
        RAISE EXCEPTION 'Pinned scope dimension requires a subject reference';
    END IF;
    RETURN NEW;
END;
$c503$ LANGUAGE plpgsql;


CREATE OR REPLACE FUNCTION c503_wp03_assertion_guard() RETURNS trigger AS $c503$
DECLARE revision_project uuid; disputed_project uuid; disputed_revision uuid;
BEGIN
    SELECT project_id INTO revision_project
      FROM history_approvalauthorityrevision WHERE revision_id = NEW.revision_id;
    IF NOT FOUND OR revision_project <> NEW.project_id THEN
        RAISE EXCEPTION 'Unresolved assertion and grant revision must share a project';
    END IF;
    PERFORM c503_wp03_validate_source_pointer(NEW.revision_id, NEW.source_field_name, NEW.source_json_pointer);
    IF NEW.disputed_scope_id IS NOT NULL THEN
        SELECT project_id, revision_id INTO disputed_project, disputed_revision
          FROM history_approvalauthorityscope WHERE scope_id = NEW.disputed_scope_id;
        IF NOT FOUND OR disputed_project <> NEW.project_id OR disputed_revision <> NEW.revision_id THEN
            RAISE EXCEPTION 'Disputed scope must belong to the assertion exact revision and project';
        END IF;
    END IF;
    RETURN NEW;
END;
$c503$ LANGUAGE plpgsql;


CREATE OR REPLACE FUNCTION c503_wp03_resolution_guard() RETURNS trigger AS $c503$
DECLARE
    assertion_project uuid;
    assertion_revision uuid;
    assertion_field text;
    assertion_pointer text;
    scope_project uuid;
    scope_revision uuid;
    previous_assertion uuid;
    previous_sequence integer;
BEGIN
    PERFORM pg_advisory_xact_lock(hashtextextended(NEW.assertion_id::text, 0));
    SELECT project_id, revision_id, source_field_name, source_json_pointer
      INTO assertion_project, assertion_revision, assertion_field, assertion_pointer
      FROM history_unresolvedscopeassertion WHERE assertion_id = NEW.assertion_id;
    IF NOT FOUND OR assertion_project <> NEW.project_id THEN
        RAISE EXCEPTION 'Resolution and assertion must share a project';
    END IF;
    IF NEW.disposition_code NOT IN ('typed_scope_recorded', 'confirmed_not_scope', 'source_withdrawn', 'unable_to_resolve') THEN
        RAISE EXCEPTION 'Unsupported unresolved-scope resolution disposition';
    END IF;
    IF NEW.materiality_outcome NOT IN ('not_applicable', 'unassessed', 'material', 'non_material') THEN
        RAISE EXCEPTION 'Unsupported materiality outcome';
    END IF;

    IF NEW.disposition_code = 'typed_scope_recorded' THEN
        IF NEW.resulting_scope_id IS NULL THEN
            RAISE EXCEPTION 'typed_scope_recorded requires a resulting typed-scope row';
        END IF;
        SELECT project_id, revision_id INTO scope_project, scope_revision
          FROM history_approvalauthorityscope WHERE scope_id = NEW.resulting_scope_id;
        IF NOT FOUND OR scope_project <> NEW.project_id OR scope_revision <> assertion_revision THEN
            RAISE EXCEPTION 'Resulting scope must belong to the assertion exact revision and project';
        END IF;
        IF NOT EXISTS (
            SELECT 1 FROM history_approvalauthorityscopesourcemapping
             WHERE revision_id = assertion_revision
               AND source_field_name = assertion_field
               AND source_json_pointer = assertion_pointer
               AND target_scope_id = NEW.resulting_scope_id
        ) THEN
            RAISE EXCEPTION 'typed_scope_recorded requires a matching source-mapping edge';
        END IF;
    ELSIF NEW.resulting_scope_id IS NOT NULL THEN
        RAISE EXCEPTION 'Only typed_scope_recorded may reference a resulting scope';
    END IF;

    IF NEW.sequence_no = 1 THEN
        IF NEW.supersedes_resolution_id IS NOT NULL THEN
            RAISE EXCEPTION 'First assertion resolution cannot have a predecessor';
        END IF;
        IF EXISTS (SELECT 1 FROM history_unresolvedscopeassertionresolution WHERE assertion_id = NEW.assertion_id) THEN
            RAISE EXCEPTION 'Assertion resolution root already exists';
        END IF;
    ELSE
        SELECT assertion_id, sequence_no INTO previous_assertion, previous_sequence
          FROM history_unresolvedscopeassertionresolution
         WHERE resolution_id = NEW.supersedes_resolution_id;
        IF NOT FOUND OR previous_assertion <> NEW.assertion_id OR previous_sequence <> NEW.sequence_no - 1 THEN
            RAISE EXCEPTION 'Resolution must point to the immediately preceding record in the same assertion chain';
        END IF;
    END IF;
    RETURN NEW;
END;
$c503$ LANGUAGE plpgsql;


CREATE OR REPLACE FUNCTION c503_wp03_mapping_guard() RETURNS trigger AS $c503$
DECLARE revision_project uuid; scope_project uuid; scope_revision uuid; prior_project uuid; prior_revision uuid;
BEGIN
    PERFORM pg_advisory_xact_lock(hashtextextended(NEW.revision_id::text, 0));
    SELECT project_id INTO revision_project
      FROM history_approvalauthorityrevision WHERE revision_id = NEW.revision_id;
    SELECT project_id, revision_id INTO scope_project, scope_revision
      FROM history_approvalauthorityscope WHERE scope_id = NEW.target_scope_id;
    IF revision_project IS NULL OR revision_project <> NEW.project_id
       OR scope_project IS NULL OR scope_project <> NEW.project_id OR scope_revision <> NEW.revision_id THEN
        RAISE EXCEPTION 'Source mapping, revision and target scope must share the exact project and revision';
    END IF;
    PERFORM c503_wp03_validate_source_pointer(NEW.revision_id, NEW.source_field_name, NEW.source_json_pointer);
    IF COALESCE(NEW.mapping_reason, '') = '' OR COALESCE(NEW.source_reference, '') = '' THEN
        RAISE EXCEPTION 'Source mapping rationale and provenance are required';
    END IF;
    IF NEW.supersedes_mapping_id IS NOT NULL THEN
        SELECT project_id, revision_id INTO prior_project, prior_revision
          FROM history_approvalauthorityscopesourcemapping WHERE mapping_id = NEW.supersedes_mapping_id;
        IF NOT FOUND OR prior_project <> NEW.project_id OR prior_revision <> NEW.revision_id
           OR COALESCE(NEW.correction_reason, '') = '' THEN
            RAISE EXCEPTION 'Superseding mapping must remain in the same revision/project and include a correction reason';
        END IF;
    END IF;
    RETURN NEW;
END;
$c503$ LANGUAGE plpgsql;


CREATE OR REPLACE FUNCTION c503_wp03_mapping_correction_guard() RETURNS trigger AS $c503$
DECLARE mapping_project uuid; previous_sequence integer;
BEGIN
    PERFORM pg_advisory_xact_lock(hashtextextended(NEW.mapping_id::text, 0));
    SELECT project_id INTO mapping_project
      FROM history_approvalauthorityscopesourcemapping WHERE mapping_id = NEW.mapping_id;
    IF NOT FOUND OR mapping_project <> NEW.project_id THEN
        RAISE EXCEPTION 'Mapping correction and mapping must share a project';
    END IF;
    SELECT COALESCE(MAX(correction_sequence), 0) INTO previous_sequence
      FROM history_approvalauthorityscopesourcemappingcorrection WHERE mapping_id = NEW.mapping_id;
    IF NEW.correction_sequence <> previous_sequence + 1 THEN
        RAISE EXCEPTION 'Mapping-correction sequence must be contiguous';
    END IF;
    RETURN NEW;
END;
$c503$ LANGUAGE plpgsql;


CREATE OR REPLACE FUNCTION c503_wp03_event_attribution_guard() RETURNS trigger AS $c503$
BEGIN
    IF NEW.actor_kind NOT IN ('individual', 'system', 'imported') THEN
        RAISE EXCEPTION 'Unsupported WP03 event actor kind';
    END IF;
    IF NEW.actor_kind = 'individual' AND NEW.actor_id IS NULL THEN
        RAISE EXCEPTION 'Individual WP03 event attribution requires an actor account';
    END IF;
    IF COALESCE(NEW.actor_display_name, '') = '' THEN
        RAISE EXCEPTION 'WP03 event attribution requires an actor/source display snapshot';
    END IF;
    IF NEW.time_quality = 'unknown' AND NEW.occurred_at IS NOT NULL THEN
        RAISE EXCEPTION 'Unknown WP03 event time cannot carry an occurrence timestamp';
    END IF;
    IF NEW.time_quality <> 'unknown' AND NEW.occurred_at IS NULL THEN
        RAISE EXCEPTION 'Missing WP03 event time must be marked unknown';
    END IF;
    RETURN NEW;
END;
$c503$ LANGUAGE plpgsql;


CREATE OR REPLACE FUNCTION c503_wp03_reject_mutation() RETURNS trigger AS $c503$
BEGIN
    RAISE EXCEPTION 'C503-WP03 historical records are immutable; append a correction or new record';
END;
$c503$ LANGUAGE plpgsql;


CREATE OR REPLACE FUNCTION c503_wp03_evidence_target_guard() RETURNS trigger AS $c503$
DECLARE
    target_project uuid;
    target_revision uuid;
    asset_project uuid;
BEGIN
    IF TG_OP = 'DELETE' THEN
        IF OLD.target_type IN (
            'unresolved_scope_assertion',
            'unresolved_scope_assertion_resolution',
            'approval_authority_scope_source_mapping'
        ) THEN
            RAISE EXCEPTION 'WP03 EvidenceLink history cannot be deleted; withdraw the relationship';
        END IF;
        RETURN OLD;
    END IF;

    IF TG_OP = 'UPDATE' THEN
        IF OLD.target_type NOT IN (
            'unresolved_scope_assertion',
            'unresolved_scope_assertion_resolution',
            'approval_authority_scope_source_mapping'
        ) AND NEW.target_type NOT IN (
            'unresolved_scope_assertion',
            'unresolved_scope_assertion_resolution',
            'approval_authority_scope_source_mapping'
        ) THEN
            RETURN NEW;
        END IF;
        IF NEW.evidence_asset_id IS DISTINCT FROM OLD.evidence_asset_id
           OR NEW.target_type IS DISTINCT FROM OLD.target_type
           OR NEW.target_record_id IS DISTINCT FROM OLD.target_record_id
           OR NEW.target_revision_id IS DISTINCT FROM OLD.target_revision_id
           OR NEW.purpose IS DISTINCT FROM OLD.purpose
           OR NEW.created_by_id IS DISTINCT FROM OLD.created_by_id
           OR NEW.created_at IS DISTINCT FROM OLD.created_at THEN
            RAISE EXCEPTION 'WP03 EvidenceLink target identity is immutable';
        END IF;
        IF OLD.withdrawn_at IS NOT NULL OR NEW.withdrawn_at IS NULL
           OR NEW.withdrawn_by_id IS NULL OR COALESCE(NEW.withdrawal_reason, '') = '' THEN
            RAISE EXCEPTION 'WP03 EvidenceLink update is permitted only for one complete withdrawal';
        END IF;
        IF NOT EXISTS (
            SELECT 1 FROM evidence_evidencelinkwithdrawal w
             WHERE w.evidence_link_id = OLD.evidence_link_id
               AND w.actor_id = NEW.withdrawn_by_id
               AND w.occurred_at = NEW.withdrawn_at
               AND w.reason = NEW.withdrawal_reason
        ) THEN
            RAISE EXCEPTION 'WP03 EvidenceLink withdrawal requires its immutable withdrawal event';
        END IF;
        RETURN NEW;
    END IF;

    IF NEW.target_type = 'unresolved_scope_assertion' THEN
        SELECT project_id, revision_id INTO target_project, target_revision
          FROM history_unresolvedscopeassertion WHERE assertion_id = NEW.target_record_id;
    ELSIF NEW.target_type = 'unresolved_scope_assertion_resolution' THEN
        SELECT r.project_id, a.revision_id INTO target_project, target_revision
          FROM history_unresolvedscopeassertionresolution r
          JOIN history_unresolvedscopeassertion a ON a.assertion_id = r.assertion_id
         WHERE r.resolution_id = NEW.target_record_id;
    ELSIF NEW.target_type = 'approval_authority_scope_source_mapping' THEN
        SELECT project_id, revision_id INTO target_project, target_revision
          FROM history_approvalauthorityscopesourcemapping WHERE mapping_id = NEW.target_record_id;
    ELSE
        RETURN NEW;
    END IF;

    SELECT project_id INTO asset_project
      FROM evidence_evidenceasset WHERE evidence_asset_id = NEW.evidence_asset_id;
    IF target_project IS NULL OR asset_project IS NULL
       OR target_project <> asset_project OR target_revision <> NEW.target_revision_id THEN
        RAISE EXCEPTION 'WP03 EvidenceLink target, exact revision and evidence asset must share one project';
    END IF;
    RETURN NEW;
END;
$c503$ LANGUAGE plpgsql;


CREATE TRIGGER c503_wp03_scope_creator_trg
BEFORE INSERT ON history_approvalauthorityscope
FOR EACH ROW EXECUTE FUNCTION c503_creator_attribution_integrity();

CREATE TRIGGER c503_wp03_assert_creator_trg
BEFORE INSERT ON history_unresolvedscopeassertion
FOR EACH ROW EXECUTE FUNCTION c503_creator_attribution_integrity();

CREATE TRIGGER c503_wp03_map_creator_trg
BEFORE INSERT ON history_approvalauthorityscopesourcemapping
FOR EACH ROW EXECUTE FUNCTION c503_creator_attribution_integrity();

CREATE TRIGGER c503_wp03_resolution_actor_trg
BEFORE INSERT ON history_unresolvedscopeassertionresolution
FOR EACH ROW EXECUTE FUNCTION c503_wp03_event_attribution_guard();

CREATE TRIGGER c503_wp03_map_corr_actor_trg
BEFORE INSERT ON history_approvalauthorityscopesourcemappingcorrection
FOR EACH ROW EXECUTE FUNCTION c503_wp03_event_attribution_guard();


CREATE TRIGGER c503_wp03_scope_guard_trg
BEFORE INSERT ON history_approvalauthorityscope
FOR EACH ROW EXECUTE FUNCTION c503_wp03_scope_guard();

CREATE TRIGGER c503_wp03_assertion_guard_trg
BEFORE INSERT ON history_unresolvedscopeassertion
FOR EACH ROW EXECUTE FUNCTION c503_wp03_assertion_guard();

CREATE TRIGGER c503_wp03_resolution_guard_trg
BEFORE INSERT ON history_unresolvedscopeassertionresolution
FOR EACH ROW EXECUTE FUNCTION c503_wp03_resolution_guard();

CREATE TRIGGER c503_wp03_mapping_guard_trg
BEFORE INSERT ON history_approvalauthorityscopesourcemapping
FOR EACH ROW EXECUTE FUNCTION c503_wp03_mapping_guard();

CREATE TRIGGER c503_wp03_mapping_corr_guard_trg
BEFORE INSERT ON history_approvalauthorityscopesourcemappingcorrection
FOR EACH ROW EXECUTE FUNCTION c503_wp03_mapping_correction_guard();

CREATE TRIGGER c503_wp03_scope_immutable_trg
BEFORE UPDATE OR DELETE ON history_approvalauthorityscope
FOR EACH ROW EXECUTE FUNCTION c503_wp03_reject_mutation();

CREATE TRIGGER c503_wp03_assert_immutable_trg
BEFORE UPDATE OR DELETE ON history_unresolvedscopeassertion
FOR EACH ROW EXECUTE FUNCTION c503_wp03_reject_mutation();

CREATE TRIGGER c503_wp03_res_immutable_trg
BEFORE UPDATE OR DELETE ON history_unresolvedscopeassertionresolution
FOR EACH ROW EXECUTE FUNCTION c503_wp03_reject_mutation();

CREATE TRIGGER c503_wp03_map_immutable_trg
BEFORE UPDATE OR DELETE ON history_approvalauthorityscopesourcemapping
FOR EACH ROW EXECUTE FUNCTION c503_wp03_reject_mutation();

CREATE TRIGGER c503_wp03_map_corr_immutable_trg
BEFORE UPDATE OR DELETE ON history_approvalauthorityscopesourcemappingcorrection
FOR EACH ROW EXECUTE FUNCTION c503_wp03_reject_mutation();

CREATE TRIGGER c503_wp03_evidence_target_guard_trg
BEFORE INSERT OR UPDATE OR DELETE ON evidence_evidencelink
FOR EACH ROW EXECUTE FUNCTION c503_wp03_evidence_target_guard();
"""


REVERSE_SQL = r"""
DROP TRIGGER IF EXISTS c503_wp03_evidence_target_guard_trg ON evidence_evidencelink;
DROP TRIGGER IF EXISTS c503_wp03_map_corr_actor_trg ON history_approvalauthorityscopesourcemappingcorrection;
DROP TRIGGER IF EXISTS c503_wp03_resolution_actor_trg ON history_unresolvedscopeassertionresolution;
DROP TRIGGER IF EXISTS c503_wp03_map_creator_trg ON history_approvalauthorityscopesourcemapping;
DROP TRIGGER IF EXISTS c503_wp03_assert_creator_trg ON history_unresolvedscopeassertion;
DROP TRIGGER IF EXISTS c503_wp03_scope_creator_trg ON history_approvalauthorityscope;
DROP TRIGGER IF EXISTS c503_wp03_map_corr_immutable_trg ON history_approvalauthorityscopesourcemappingcorrection;
DROP TRIGGER IF EXISTS c503_wp03_map_immutable_trg ON history_approvalauthorityscopesourcemapping;
DROP TRIGGER IF EXISTS c503_wp03_res_immutable_trg ON history_unresolvedscopeassertionresolution;
DROP TRIGGER IF EXISTS c503_wp03_assert_immutable_trg ON history_unresolvedscopeassertion;
DROP TRIGGER IF EXISTS c503_wp03_scope_immutable_trg ON history_approvalauthorityscope;
DROP TRIGGER IF EXISTS c503_wp03_mapping_corr_guard_trg ON history_approvalauthorityscopesourcemappingcorrection;
DROP TRIGGER IF EXISTS c503_wp03_mapping_guard_trg ON history_approvalauthorityscopesourcemapping;
DROP TRIGGER IF EXISTS c503_wp03_resolution_guard_trg ON history_unresolvedscopeassertionresolution;
DROP TRIGGER IF EXISTS c503_wp03_assertion_guard_trg ON history_unresolvedscopeassertion;
DROP TRIGGER IF EXISTS c503_wp03_scope_guard_trg ON history_approvalauthorityscope;
DROP FUNCTION IF EXISTS c503_wp03_evidence_target_guard();
DROP FUNCTION IF EXISTS c503_wp03_event_attribution_guard();
DROP FUNCTION IF EXISTS c503_wp03_reject_mutation();
DROP FUNCTION IF EXISTS c503_wp03_mapping_correction_guard();
DROP FUNCTION IF EXISTS c503_wp03_mapping_guard();
DROP FUNCTION IF EXISTS c503_wp03_resolution_guard();
DROP FUNCTION IF EXISTS c503_wp03_assertion_guard();
DROP FUNCTION IF EXISTS c503_wp03_scope_guard();
DROP FUNCTION IF EXISTS c503_wp03_validate_source_pointer(uuid, text, text);
DROP FUNCTION IF EXISTS c503_wp03_resolve_json_pointer(jsonb, text);
"""


class Migration(migrations.Migration):
    dependencies = [
        ("history", "0016_c503_wp01_wp02_corrective_integrity"),
        ("evidence", "0004_evidencelinkwithdrawal"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="ApprovalAuthorityScope",
            fields=[
                ("scope_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("project_id", models.UUIDField(db_index=True)),
                ("dimension_code", models.CharField(max_length=100)),
                ("typed_value", models.JSONField()),
                ("comparison_operator", models.CharField(max_length=40)),
                ("subject_reference", models.TextField(blank=True)),
                ("source_wording", models.TextField(blank=True)),
                ("occurred_at", models.DateTimeField(blank=True, null=True)),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("creator_identity", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.individualidentity")),
                ("creator_account_binding", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.individualaccountbinding")),
                ("creator_binding_status_event", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.identitybindingstatusevent")),
                ("creator_attribution_status", models.CharField(choices=[("verified_individual", "Verified individual"), ("account_only_unverified", "Account only; individual unverified"), ("unknown", "Unknown"), ("disputed", "Disputed"), ("imported_source", "Imported source")], default="account_only_unverified", max_length=32)),
                ("created_by", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="created_approval_authority_scopes", to=settings.AUTH_USER_MODEL)),
                ("revision", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="typed_scopes", to="history.approvalauthorityrevision")),
                ("schema_version", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="typed_scope_rows", to="history.scopeschemaversion")),
            ],
            options={"ordering": ["recorded_at", "scope_id"]},
        ),
        migrations.CreateModel(
            name="UnresolvedScopeAssertion",
            fields=[
                ("assertion_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("project_id", models.UUIDField(db_index=True)),
                ("source_field_name", models.CharField(max_length=40)),
                ("source_json_pointer", models.TextField()),
                ("original_wording", models.TextField(blank=True)),
                ("reason", models.TextField()),
                ("source_reference", models.TextField()),
                ("occurred_at", models.DateTimeField(blank=True, null=True)),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("creator_identity", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.individualidentity")),
                ("creator_account_binding", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.individualaccountbinding")),
                ("creator_binding_status_event", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.identitybindingstatusevent")),
                ("creator_attribution_status", models.CharField(choices=[("verified_individual", "Verified individual"), ("account_only_unverified", "Account only; individual unverified"), ("unknown", "Unknown"), ("disputed", "Disputed"), ("imported_source", "Imported source")], default="account_only_unverified", max_length=32)),
                ("created_by", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="created_unresolved_scope_assertions", to=settings.AUTH_USER_MODEL)),
                ("disputed_scope", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="disputed_source_assertions", to="history.approvalauthorityscope")),
                ("revision", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="unresolved_scope_assertions", to="history.approvalauthorityrevision")),
            ],
            options={"ordering": ["recorded_at", "assertion_id"]},
        ),
        migrations.CreateModel(
            name="UnresolvedScopeAssertionResolution",
            fields=[
                ("resolution_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("project_id", models.UUIDField(db_index=True)),
                ("sequence_no", models.PositiveIntegerField()),
                ("disposition_code", models.CharField(choices=[("typed_scope_recorded", "Typed scope recorded"), ("confirmed_not_scope", "Confirmed not scope"), ("source_withdrawn", "Source withdrawn"), ("unable_to_resolve", "Unable to resolve")], max_length=32)),
                ("materiality_outcome", models.CharField(choices=[("not_applicable", "Not applicable"), ("unassessed", "Unassessed"), ("material", "Material"), ("non_material", "Non-material")], max_length=20)),
                ("reason", models.TextField()),
                ("source_reference", models.TextField()),
                ("actor_kind", models.CharField(choices=[("individual", "Individual"), ("system", "System process"), ("imported", "Imported source")], default="individual", max_length=16)),
                ("actor_display_name", models.CharField(max_length=255)),
                ("actor_organisation_id", models.UUIDField(blank=True, null=True)),
                ("occurred_at", models.DateTimeField(blank=True, null=True)),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("time_quality", models.CharField(choices=[("exact", "Exact"), ("approximate", "Approximate"), ("date_only", "Date only"), ("unknown", "Unknown")], default="exact", max_length=16)),
                ("effective_at", models.DateTimeField(blank=True, null=True)),
                ("actor", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to=settings.AUTH_USER_MODEL)),
                ("assertion", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="resolutions", to="history.unresolvedscopeassertion")),
                ("resulting_scope", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="source_assertion_resolutions", to="history.approvalauthorityscope")),
                ("supersedes_resolution", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="successor", to="history.unresolvedscopeassertionresolution")),
            ],
            options={"ordering": ["assertion", "sequence_no", "resolution_id"]},
        ),
        migrations.CreateModel(
            name="ApprovalAuthorityScopeSourceMapping",
            fields=[
                ("mapping_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("project_id", models.UUIDField(db_index=True)),
                ("source_field_name", models.CharField(max_length=40)),
                ("source_json_pointer", models.TextField()),
                ("mapping_reason", models.TextField()),
                ("source_reference", models.TextField()),
                ("correction_reason", models.TextField(blank=True)),
                ("occurred_at", models.DateTimeField(blank=True, null=True)),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("creator_identity", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.individualidentity")),
                ("creator_account_binding", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.individualaccountbinding")),
                ("creator_binding_status_event", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.identitybindingstatusevent")),
                ("creator_attribution_status", models.CharField(choices=[("verified_individual", "Verified individual"), ("account_only_unverified", "Account only; individual unverified"), ("unknown", "Unknown"), ("disputed", "Disputed"), ("imported_source", "Imported source")], default="account_only_unverified", max_length=32)),
                ("created_by", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="created_scope_source_mappings", to=settings.AUTH_USER_MODEL)),
                ("revision", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="scope_source_mappings", to="history.approvalauthorityrevision")),
                ("supersedes_mapping", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="superseding_mapping", to="history.approvalauthorityscopesourcemapping")),
                ("target_scope", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="source_mappings", to="history.approvalauthorityscope")),
            ],
            options={"ordering": ["recorded_at", "mapping_id"]},
        ),
        migrations.CreateModel(
            name="ApprovalAuthorityScopeSourceMappingCorrection",
            fields=[
                ("correction_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("project_id", models.UUIDField(db_index=True)),
                ("correction_sequence", models.PositiveIntegerField()),
                ("corrected_mapping_reason", models.TextField()),
                ("corrected_source_reference", models.TextField()),
                ("correction_reason", models.TextField()),
                ("actor_kind", models.CharField(choices=[("individual", "Individual"), ("system", "System process"), ("imported", "Imported source")], default="individual", max_length=16)),
                ("actor_display_name", models.CharField(max_length=255)),
                ("actor_organisation_id", models.UUIDField(blank=True, null=True)),
                ("occurred_at", models.DateTimeField(blank=True, null=True)),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("time_quality", models.CharField(choices=[("exact", "Exact"), ("approximate", "Approximate"), ("date_only", "Date only"), ("unknown", "Unknown")], default="exact", max_length=16)),
                ("actor", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to=settings.AUTH_USER_MODEL)),
                ("mapping", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="metadata_corrections", to="history.approvalauthorityscopesourcemapping")),
            ],
            options={"ordering": ["mapping", "correction_sequence"]},
        ),
        migrations.AddConstraint(
            model_name="unresolvedscopeassertionresolution",
            constraint=models.UniqueConstraint(fields=("assertion", "sequence_no"), name="c503_scope_res_seq_uniq"),
        ),
        migrations.AddConstraint(
            model_name="unresolvedscopeassertionresolution",
            constraint=models.UniqueConstraint(condition=models.Q(("supersedes_resolution__isnull", True)), fields=("assertion",), name="c503_scope_res_root_uniq"),
        ),
        migrations.AddConstraint(
            model_name="unresolvedscopeassertionresolution",
            constraint=models.UniqueConstraint(condition=models.Q(("supersedes_resolution__isnull", False)), fields=("supersedes_resolution",), name="c503_scope_res_successor_uniq"),
        ),
        migrations.AddConstraint(
            model_name="unresolvedscopeassertionresolution",
            constraint=models.CheckConstraint(condition=models.Q(("sequence_no__gte", 1)), name="c503_scope_res_seq_pos"),
        ),
        migrations.AddConstraint(
            model_name="approvalauthorityscopesourcemapping",
            constraint=models.UniqueConstraint(fields=("revision", "source_field_name", "source_json_pointer", "target_scope"), name="c503_scope_map_edge_uniq"),
        ),
        migrations.AddConstraint(
            model_name="approvalauthorityscopesourcemapping",
            constraint=models.UniqueConstraint(condition=models.Q(("supersedes_mapping__isnull", False)), fields=("supersedes_mapping",), name="c503_scope_map_successor_uniq"),
        ),
        migrations.AddConstraint(
            model_name="approvalauthorityscopesourcemappingcorrection",
            constraint=models.UniqueConstraint(fields=("mapping", "correction_sequence"), name="c503_scope_map_corr_seq_uniq"),
        ),
        migrations.AddConstraint(
            model_name="approvalauthorityscopesourcemappingcorrection",
            constraint=models.CheckConstraint(condition=models.Q(("correction_sequence__gte", 1)), name="c503_scope_map_corr_pos"),
        ),
        migrations.AddIndex(model_name="approvalauthorityscope", index=models.Index(fields=["project_id", "revision"], name="c503_scope_proj_rev_idx")),
        migrations.AddIndex(model_name="approvalauthorityscope", index=models.Index(fields=["revision", "dimension_code"], name="c503_scope_dim_idx")),
        migrations.AddIndex(model_name="unresolvedscopeassertion", index=models.Index(fields=["project_id", "revision"], name="c503_assert_proj_rev_idx")),
        migrations.AddIndex(model_name="unresolvedscopeassertion", index=models.Index(fields=["revision", "source_field_name"], name="c503_assert_source_idx")),
        migrations.AddIndex(model_name="unresolvedscopeassertionresolution", index=models.Index(fields=["project_id", "assertion"], name="c503_res_proj_assert_idx")),
        migrations.AddIndex(model_name="approvalauthorityscopesourcemapping", index=models.Index(fields=["project_id", "revision"], name="c503_map_proj_rev_idx")),
        migrations.AddIndex(model_name="approvalauthorityscopesourcemapping", index=models.Index(fields=["revision", "source_field_name"], name="c503_map_source_idx")),
        migrations.RunSQL(FORWARD_SQL, REVERSE_SQL),
        migrations.RunPython(migrations.RunPython.noop),
    ]

           OR value_text = '-0' THEN
            RAISE EXCEPTION 'Decimal typed scope values must be canonical base-10 JSON strings';
        END IF;
        max_precision := NULLIF(selected_dimension ->> 'precision', '')::integer;
        max_scale := NULLIF(selected_dimension ->> 'scale', '')::integer;
        significant_digits := ltrim(regexp_replace(value_text, '[^0-9]', '', 'g'), '0');
        actual_precision := CASE WHEN significant_digits = '' THEN 1 ELSE length(significant_digits) END;
        actual_scale := CASE WHEN strpos(value_text, '.') = 0 THEN 0 ELSE length(split_part(value_text, '.', 2)) END;
        IF max_precision IS NOT NULL AND actual_precision > max_precision THEN
            RAISE EXCEPTION 'Decimal typed scope value exceeds pinned schema precision';
        END IF;
        IF max_scale IS NOT NULL AND actual_scale > max_scale THEN
            RAISE EXCEPTION 'Decimal typed scope value exceeds pinned schema scale';
        END IF;
    ELSIF selected_type = 'boolean' AND jsonb_typeof(NEW.typed_value) <> 'boolean' THEN
        RAISE EXCEPTION 'Typed scope value must be a JSON boolean';
    ELSIF selected_type IN ('date', 'datetime', 'uuid') AND jsonb_typeof(NEW.typed_value) <> 'string' THEN
        RAISE EXCEPTION 'Typed scope value must be a JSON string for this schema type';
    END IF;
    IF COALESCE((selected_dimension ->> 'subject_reference_required')::boolean, FALSE)
       AND COALESCE(NEW.subject_reference, '') = '' THEN
        RAISE EXCEPTION 'Pinned scope dimension requires a subject reference';
    END IF;
    RETURN NEW;
END;
$c503$ LANGUAGE plpgsql;


CREATE OR REPLACE FUNCTION c503_wp03_assertion_guard() RETURNS trigger AS $c503$
DECLARE revision_project uuid; disputed_project uuid; disputed_revision uuid;
BEGIN
    SELECT project_id INTO revision_project
      FROM history_approvalauthorityrevision WHERE revision_id = NEW.revision_id;
    IF NOT FOUND OR revision_project <> NEW.project_id THEN
        RAISE EXCEPTION 'Unresolved assertion and grant revision must share a project';
    END IF;
    PERFORM c503_wp03_validate_source_pointer(NEW.revision_id, NEW.source_field_name, NEW.source_json_pointer);
    IF NEW.disputed_scope_id IS NOT NULL THEN
        SELECT project_id, revision_id INTO disputed_project, disputed_revision
          FROM history_approvalauthorityscope WHERE scope_id = NEW.disputed_scope_id;
        IF NOT FOUND OR disputed_project <> NEW.project_id OR disputed_revision <> NEW.revision_id THEN
            RAISE EXCEPTION 'Disputed scope must belong to the assertion exact revision and project';
        END IF;
    END IF;
    RETURN NEW;
END;
$c503$ LANGUAGE plpgsql;


CREATE OR REPLACE FUNCTION c503_wp03_resolution_guard() RETURNS trigger AS $c503$
DECLARE
    assertion_project uuid;
    assertion_revision uuid;
    assertion_field text;
    assertion_pointer text;
    scope_project uuid;
    scope_revision uuid;
    previous_assertion uuid;
    previous_sequence integer;
BEGIN
    PERFORM pg_advisory_xact_lock(hashtextextended(NEW.assertion_id::text, 0));
    SELECT project_id, revision_id, source_field_name, source_json_pointer
      INTO assertion_project, assertion_revision, assertion_field, assertion_pointer
      FROM history_unresolvedscopeassertion WHERE assertion_id = NEW.assertion_id;
    IF NOT FOUND OR assertion_project <> NEW.project_id THEN
        RAISE EXCEPTION 'Resolution and assertion must share a project';
    END IF;
    IF NEW.disposition_code NOT IN ('typed_scope_recorded', 'confirmed_not_scope', 'source_withdrawn', 'unable_to_resolve') THEN
        RAISE EXCEPTION 'Unsupported unresolved-scope resolution disposition';
    END IF;
    IF NEW.materiality_outcome NOT IN ('not_applicable', 'unassessed', 'material', 'non_material') THEN
        RAISE EXCEPTION 'Unsupported materiality outcome';
    END IF;

    IF NEW.disposition_code = 'typed_scope_recorded' THEN
        IF NEW.resulting_scope_id IS NULL THEN
            RAISE EXCEPTION 'typed_scope_recorded requires a resulting typed-scope row';
        END IF;
        SELECT project_id, revision_id INTO scope_project, scope_revision
          FROM history_approvalauthorityscope WHERE scope_id = NEW.resulting_scope_id;
        IF NOT FOUND OR scope_project <> NEW.project_id OR scope_revision <> assertion_revision THEN
            RAISE EXCEPTION 'Resulting scope must belong to the assertion exact revision and project';
        END IF;
        IF NOT EXISTS (
            SELECT 1 FROM history_approvalauthorityscopesourcemapping
             WHERE revision_id = assertion_revision
               AND source_field_name = assertion_field
               AND source_json_pointer = assertion_pointer
               AND target_scope_id = NEW.resulting_scope_id
        ) THEN
            RAISE EXCEPTION 'typed_scope_recorded requires a matching source-mapping edge';
        END IF;
    ELSIF NEW.resulting_scope_id IS NOT NULL THEN
        RAISE EXCEPTION 'Only typed_scope_recorded may reference a resulting scope';
    END IF;

    IF NEW.sequence_no = 1 THEN
        IF NEW.supersedes_resolution_id IS NOT NULL THEN
            RAISE EXCEPTION 'First assertion resolution cannot have a predecessor';
        END IF;
        IF EXISTS (SELECT 1 FROM history_unresolvedscopeassertionresolution WHERE assertion_id = NEW.assertion_id) THEN
            RAISE EXCEPTION 'Assertion resolution root already exists';
        END IF;
    ELSE
        SELECT assertion_id, sequence_no INTO previous_assertion, previous_sequence
          FROM history_unresolvedscopeassertionresolution
         WHERE resolution_id = NEW.supersedes_resolution_id;
        IF NOT FOUND OR previous_assertion <> NEW.assertion_id OR previous_sequence <> NEW.sequence_no - 1 THEN
            RAISE EXCEPTION 'Resolution must point to the immediately preceding record in the same assertion chain';
        END IF;
    END IF;
    RETURN NEW;
END;
$c503$ LANGUAGE plpgsql;


CREATE OR REPLACE FUNCTION c503_wp03_mapping_guard() RETURNS trigger AS $c503$
DECLARE revision_project uuid; scope_project uuid; scope_revision uuid; prior_project uuid; prior_revision uuid;
BEGIN
    PERFORM pg_advisory_xact_lock(hashtextextended(NEW.revision_id::text, 0));
    SELECT project_id INTO revision_project
      FROM history_approvalauthorityrevision WHERE revision_id = NEW.revision_id;
    SELECT project_id, revision_id INTO scope_project, scope_revision
      FROM history_approvalauthorityscope WHERE scope_id = NEW.target_scope_id;
    IF revision_project IS NULL OR revision_project <> NEW.project_id
       OR scope_project IS NULL OR scope_project <> NEW.project_id OR scope_revision <> NEW.revision_id THEN
        RAISE EXCEPTION 'Source mapping, revision and target scope must share the exact project and revision';
    END IF;
    PERFORM c503_wp03_validate_source_pointer(NEW.revision_id, NEW.source_field_name, NEW.source_json_pointer);
    IF COALESCE(NEW.mapping_reason, '') = '' OR COALESCE(NEW.source_reference, '') = '' THEN
        RAISE EXCEPTION 'Source mapping rationale and provenance are required';
    END IF;
    IF NEW.supersedes_mapping_id IS NOT NULL THEN
        SELECT project_id, revision_id INTO prior_project, prior_revision
          FROM history_approvalauthorityscopesourcemapping WHERE mapping_id = NEW.supersedes_mapping_id;
        IF NOT FOUND OR prior_project <> NEW.project_id OR prior_revision <> NEW.revision_id
           OR COALESCE(NEW.correction_reason, '') = '' THEN
            RAISE EXCEPTION 'Superseding mapping must remain in the same revision/project and include a correction reason';
        END IF;
    END IF;
    RETURN NEW;
END;
$c503$ LANGUAGE plpgsql;


CREATE OR REPLACE FUNCTION c503_wp03_mapping_correction_guard() RETURNS trigger AS $c503$
DECLARE mapping_project uuid; previous_sequence integer;
BEGIN
    PERFORM pg_advisory_xact_lock(hashtextextended(NEW.mapping_id::text, 0));
    SELECT project_id INTO mapping_project
      FROM history_approvalauthorityscopesourcemapping WHERE mapping_id = NEW.mapping_id;
    IF NOT FOUND OR mapping_project <> NEW.project_id THEN
        RAISE EXCEPTION 'Mapping correction and mapping must share a project';
    END IF;
    SELECT COALESCE(MAX(correction_sequence), 0) INTO previous_sequence
      FROM history_approvalauthorityscopesourcemappingcorrection WHERE mapping_id = NEW.mapping_id;
    IF NEW.correction_sequence <> previous_sequence + 1 THEN
        RAISE EXCEPTION 'Mapping-correction sequence must be contiguous';
    END IF;
    RETURN NEW;
END;
$c503$ LANGUAGE plpgsql;


CREATE OR REPLACE FUNCTION c503_wp03_reject_mutation() RETURNS trigger AS $c503$
BEGIN
    RAISE EXCEPTION 'C503-WP03 historical records are immutable; append a correction or new record';
END;
$c503$ LANGUAGE plpgsql;


CREATE OR REPLACE FUNCTION c503_wp03_evidence_target_guard() RETURNS trigger AS $c503$
DECLARE
    target_project uuid;
    target_revision uuid;
    asset_project uuid;
BEGIN
    IF TG_OP = 'DELETE' THEN
        IF OLD.target_type IN (
            'unresolved_scope_assertion',
            'unresolved_scope_assertion_resolution',
            'approval_authority_scope_source_mapping'
        ) THEN
            RAISE EXCEPTION 'WP03 EvidenceLink history cannot be deleted; withdraw the relationship';
        END IF;
        RETURN OLD;
    END IF;

    IF TG_OP = 'UPDATE' THEN
        IF OLD.target_type NOT IN (
            'unresolved_scope_assertion',
            'unresolved_scope_assertion_resolution',
            'approval_authority_scope_source_mapping'
        ) AND NEW.target_type NOT IN (
            'unresolved_scope_assertion',
            'unresolved_scope_assertion_resolution',
            'approval_authority_scope_source_mapping'
        ) THEN
            RETURN NEW;
        END IF;
        IF NEW.evidence_asset_id IS DISTINCT FROM OLD.evidence_asset_id
           OR NEW.target_type IS DISTINCT FROM OLD.target_type
           OR NEW.target_record_id IS DISTINCT FROM OLD.target_record_id
           OR NEW.target_revision_id IS DISTINCT FROM OLD.target_revision_id
           OR NEW.purpose IS DISTINCT FROM OLD.purpose
           OR NEW.created_by_id IS DISTINCT FROM OLD.created_by_id
           OR NEW.created_at IS DISTINCT FROM OLD.created_at THEN
            RAISE EXCEPTION 'WP03 EvidenceLink target identity is immutable';
        END IF;
        IF OLD.withdrawn_at IS NOT NULL OR NEW.withdrawn_at IS NULL
           OR NEW.withdrawn_by_id IS NULL OR COALESCE(NEW.withdrawal_reason, '') = '' THEN
            RAISE EXCEPTION 'WP03 EvidenceLink update is permitted only for one complete withdrawal';
        END IF;
        RETURN NEW;
    END IF;

    IF NEW.target_type = 'unresolved_scope_assertion' THEN
        SELECT project_id, revision_id INTO target_project, target_revision
          FROM history_unresolvedscopeassertion WHERE assertion_id = NEW.target_record_id;
    ELSIF NEW.target_type = 'unresolved_scope_assertion_resolution' THEN
        SELECT r.project_id, a.revision_id INTO target_project, target_revision
          FROM history_unresolvedscopeassertionresolution r
          JOIN history_unresolvedscopeassertion a ON a.assertion_id = r.assertion_id
         WHERE r.resolution_id = NEW.target_record_id;
    ELSIF NEW.target_type = 'approval_authority_scope_source_mapping' THEN
        SELECT project_id, revision_id INTO target_project, target_revision
          FROM history_approvalauthorityscopesourcemapping WHERE mapping_id = NEW.target_record_id;
    ELSE
        RETURN NEW;
    END IF;

    SELECT project_id INTO asset_project
      FROM evidence_evidenceasset WHERE evidence_asset_id = NEW.evidence_asset_id;
    IF target_project IS NULL OR asset_project IS NULL
       OR target_project <> asset_project OR target_revision <> NEW.target_revision_id THEN
        RAISE EXCEPTION 'WP03 EvidenceLink target, exact revision and evidence asset must share one project';
    END IF;
    RETURN NEW;
END;
$c503$ LANGUAGE plpgsql;


CREATE TRIGGER c503_wp03_scope_guard_trg
BEFORE INSERT ON history_approvalauthorityscope
FOR EACH ROW EXECUTE FUNCTION c503_wp03_scope_guard();

CREATE TRIGGER c503_wp03_assertion_guard_trg
BEFORE INSERT ON history_unresolvedscopeassertion
FOR EACH ROW EXECUTE FUNCTION c503_wp03_assertion_guard();

CREATE TRIGGER c503_wp03_resolution_guard_trg
BEFORE INSERT ON history_unresolvedscopeassertionresolution
FOR EACH ROW EXECUTE FUNCTION c503_wp03_resolution_guard();

CREATE TRIGGER c503_wp03_mapping_guard_trg
BEFORE INSERT ON history_approvalauthorityscopesourcemapping
FOR EACH ROW EXECUTE FUNCTION c503_wp03_mapping_guard();

CREATE TRIGGER c503_wp03_mapping_corr_guard_trg
BEFORE INSERT ON history_approvalauthorityscopesourcemappingcorrection
FOR EACH ROW EXECUTE FUNCTION c503_wp03_mapping_correction_guard();

CREATE TRIGGER c503_wp03_scope_immutable_trg
BEFORE UPDATE OR DELETE ON history_approvalauthorityscope
FOR EACH ROW EXECUTE FUNCTION c503_wp03_reject_mutation();

CREATE TRIGGER c503_wp03_assert_immutable_trg
BEFORE UPDATE OR DELETE ON history_unresolvedscopeassertion
FOR EACH ROW EXECUTE FUNCTION c503_wp03_reject_mutation();

CREATE TRIGGER c503_wp03_res_immutable_trg
BEFORE UPDATE OR DELETE ON history_unresolvedscopeassertionresolution
FOR EACH ROW EXECUTE FUNCTION c503_wp03_reject_mutation();

CREATE TRIGGER c503_wp03_map_immutable_trg
BEFORE UPDATE OR DELETE ON history_approvalauthorityscopesourcemapping
FOR EACH ROW EXECUTE FUNCTION c503_wp03_reject_mutation();

CREATE TRIGGER c503_wp03_map_corr_immutable_trg
BEFORE UPDATE OR DELETE ON history_approvalauthorityscopesourcemappingcorrection
FOR EACH ROW EXECUTE FUNCTION c503_wp03_reject_mutation();

CREATE TRIGGER c503_wp03_evidence_target_guard_trg
BEFORE INSERT OR UPDATE OR DELETE ON evidence_evidencelink
FOR EACH ROW EXECUTE FUNCTION c503_wp03_evidence_target_guard();
"""


REVERSE_SQL = r"""
DROP TRIGGER IF EXISTS c503_wp03_evidence_target_guard_trg ON evidence_evidencelink;
DROP TRIGGER IF EXISTS c503_wp03_map_corr_immutable_trg ON history_approvalauthorityscopesourcemappingcorrection;
DROP TRIGGER IF EXISTS c503_wp03_map_immutable_trg ON history_approvalauthorityscopesourcemapping;
DROP TRIGGER IF EXISTS c503_wp03_res_immutable_trg ON history_unresolvedscopeassertionresolution;
DROP TRIGGER IF EXISTS c503_wp03_assert_immutable_trg ON history_unresolvedscopeassertion;
DROP TRIGGER IF EXISTS c503_wp03_scope_immutable_trg ON history_approvalauthorityscope;
DROP TRIGGER IF EXISTS c503_wp03_mapping_corr_guard_trg ON history_approvalauthorityscopesourcemappingcorrection;
DROP TRIGGER IF EXISTS c503_wp03_mapping_guard_trg ON history_approvalauthorityscopesourcemapping;
DROP TRIGGER IF EXISTS c503_wp03_resolution_guard_trg ON history_unresolvedscopeassertionresolution;
DROP TRIGGER IF EXISTS c503_wp03_assertion_guard_trg ON history_unresolvedscopeassertion;
DROP TRIGGER IF EXISTS c503_wp03_scope_guard_trg ON history_approvalauthorityscope;
DROP FUNCTION IF EXISTS c503_wp03_evidence_target_guard();
DROP FUNCTION IF EXISTS c503_wp03_reject_mutation();
DROP FUNCTION IF EXISTS c503_wp03_mapping_correction_guard();
DROP FUNCTION IF EXISTS c503_wp03_mapping_guard();
DROP FUNCTION IF EXISTS c503_wp03_resolution_guard();
DROP FUNCTION IF EXISTS c503_wp03_assertion_guard();
DROP FUNCTION IF EXISTS c503_wp03_scope_guard();
DROP FUNCTION IF EXISTS c503_wp03_validate_source_pointer(uuid, text, text);
DROP FUNCTION IF EXISTS c503_wp03_resolve_json_pointer(jsonb, text);
"""


class Migration(migrations.Migration):
    dependencies = [
        ("history", "0016_c503_wp01_wp02_corrective_integrity"),
        ("evidence", "0004_evidencelinkwithdrawal"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="ApprovalAuthorityScope",
            fields=[
                ("scope_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("project_id", models.UUIDField(db_index=True)),
                ("dimension_code", models.CharField(max_length=100)),
                ("typed_value", models.JSONField()),
                ("comparison_operator", models.CharField(max_length=40)),
                ("subject_reference", models.TextField(blank=True)),
                ("source_wording", models.TextField(blank=True)),
                ("occurred_at", models.DateTimeField(blank=True, null=True)),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("creator_identity", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.individualidentity")),
                ("creator_account_binding", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.individualaccountbinding")),
                ("creator_binding_status_event", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.identitybindingstatusevent")),
                ("creator_attribution_status", models.CharField(choices=[("verified_individual", "Verified individual"), ("account_only_unverified", "Account only; individual unverified"), ("unknown", "Unknown"), ("disputed", "Disputed"), ("imported_source", "Imported source")], default="account_only_unverified", max_length=32)),
                ("created_by", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="created_approval_authority_scopes", to=settings.AUTH_USER_MODEL)),
                ("revision", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="typed_scopes", to="history.approvalauthorityrevision")),
                ("schema_version", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="typed_scope_rows", to="history.scopeschemaversion")),
            ],
            options={"ordering": ["recorded_at", "scope_id"]},
        ),
        migrations.CreateModel(
            name="UnresolvedScopeAssertion",
            fields=[
                ("assertion_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("project_id", models.UUIDField(db_index=True)),
                ("source_field_name", models.CharField(max_length=40)),
                ("source_json_pointer", models.TextField()),
                ("original_wording", models.TextField(blank=True)),
                ("reason", models.TextField()),
                ("source_reference", models.TextField()),
                ("occurred_at", models.DateTimeField(blank=True, null=True)),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("creator_identity", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.individualidentity")),
                ("creator_account_binding", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.individualaccountbinding")),
                ("creator_binding_status_event", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.identitybindingstatusevent")),
                ("creator_attribution_status", models.CharField(choices=[("verified_individual", "Verified individual"), ("account_only_unverified", "Account only; individual unverified"), ("unknown", "Unknown"), ("disputed", "Disputed"), ("imported_source", "Imported source")], default="account_only_unverified", max_length=32)),
                ("created_by", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="created_unresolved_scope_assertions", to=settings.AUTH_USER_MODEL)),
                ("disputed_scope", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="disputed_source_assertions", to="history.approvalauthorityscope")),
                ("revision", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="unresolved_scope_assertions", to="history.approvalauthorityrevision")),
            ],
            options={"ordering": ["recorded_at", "assertion_id"]},
        ),
        migrations.CreateModel(
            name="UnresolvedScopeAssertionResolution",
            fields=[
                ("resolution_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("project_id", models.UUIDField(db_index=True)),
                ("sequence_no", models.PositiveIntegerField()),
                ("disposition_code", models.CharField(choices=[("typed_scope_recorded", "Typed scope recorded"), ("confirmed_not_scope", "Confirmed not scope"), ("source_withdrawn", "Source withdrawn"), ("unable_to_resolve", "Unable to resolve")], max_length=32)),
                ("materiality_outcome", models.CharField(choices=[("not_applicable", "Not applicable"), ("unassessed", "Unassessed"), ("material", "Material"), ("non_material", "Non-material")], max_length=20)),
                ("reason", models.TextField()),
                ("source_reference", models.TextField()),
                ("actor_kind", models.CharField(choices=[("individual", "Individual"), ("system", "System process"), ("imported", "Imported source")], default="individual", max_length=16)),
                ("actor_display_name", models.CharField(max_length=255)),
                ("actor_organisation_id", models.UUIDField(blank=True, null=True)),
                ("occurred_at", models.DateTimeField(blank=True, null=True)),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("time_quality", models.CharField(choices=[("exact", "Exact"), ("approximate", "Approximate"), ("date_only", "Date only"), ("unknown", "Unknown")], default="exact", max_length=16)),
                ("effective_at", models.DateTimeField(blank=True, null=True)),
                ("actor", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to=settings.AUTH_USER_MODEL)),
                ("assertion", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="resolutions", to="history.unresolvedscopeassertion")),
                ("resulting_scope", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="source_assertion_resolutions", to="history.approvalauthorityscope")),
                ("supersedes_resolution", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="successor", to="history.unresolvedscopeassertionresolution")),
            ],
            options={"ordering": ["assertion", "sequence_no", "resolution_id"]},
        ),
        migrations.CreateModel(
            name="ApprovalAuthorityScopeSourceMapping",
            fields=[
                ("mapping_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("project_id", models.UUIDField(db_index=True)),
                ("source_field_name", models.CharField(max_length=40)),
                ("source_json_pointer", models.TextField()),
                ("mapping_reason", models.TextField()),
                ("source_reference", models.TextField()),
                ("correction_reason", models.TextField(blank=True)),
                ("occurred_at", models.DateTimeField(blank=True, null=True)),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("creator_identity", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.individualidentity")),
                ("creator_account_binding", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.individualaccountbinding")),
                ("creator_binding_status_event", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.identitybindingstatusevent")),
                ("creator_attribution_status", models.CharField(choices=[("verified_individual", "Verified individual"), ("account_only_unverified", "Account only; individual unverified"), ("unknown", "Unknown"), ("disputed", "Disputed"), ("imported_source", "Imported source")], default="account_only_unverified", max_length=32)),
                ("created_by", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="created_scope_source_mappings", to=settings.AUTH_USER_MODEL)),
                ("revision", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="scope_source_mappings", to="history.approvalauthorityrevision")),
                ("supersedes_mapping", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="superseding_mapping", to="history.approvalauthorityscopesourcemapping")),
                ("target_scope", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="source_mappings", to="history.approvalauthorityscope")),
            ],
            options={"ordering": ["recorded_at", "mapping_id"]},
        ),
        migrations.CreateModel(
            name="ApprovalAuthorityScopeSourceMappingCorrection",
            fields=[
                ("correction_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("project_id", models.UUIDField(db_index=True)),
                ("correction_sequence", models.PositiveIntegerField()),
                ("corrected_mapping_reason", models.TextField()),
                ("corrected_source_reference", models.TextField()),
                ("correction_reason", models.TextField()),
                ("actor_kind", models.CharField(choices=[("individual", "Individual"), ("system", "System process"), ("imported", "Imported source")], default="individual", max_length=16)),
                ("actor_display_name", models.CharField(max_length=255)),
                ("actor_organisation_id", models.UUIDField(blank=True, null=True)),
                ("occurred_at", models.DateTimeField(blank=True, null=True)),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("time_quality", models.CharField(choices=[("exact", "Exact"), ("approximate", "Approximate"), ("date_only", "Date only"), ("unknown", "Unknown")], default="exact", max_length=16)),
                ("actor", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to=settings.AUTH_USER_MODEL)),
                ("mapping", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="metadata_corrections", to="history.approvalauthorityscopesourcemapping")),
            ],
            options={"ordering": ["mapping", "correction_sequence"]},
        ),
        migrations.AddConstraint(
            model_name="unresolvedscopeassertionresolution",
            constraint=models.UniqueConstraint(fields=("assertion", "sequence_no"), name="c503_scope_res_seq_uniq"),
        ),
        migrations.AddConstraint(
            model_name="unresolvedscopeassertionresolution",
            constraint=models.UniqueConstraint(condition=models.Q(("supersedes_resolution__isnull", True)), fields=("assertion",), name="c503_scope_res_root_uniq"),
        ),
        migrations.AddConstraint(
            model_name="unresolvedscopeassertionresolution",
            constraint=models.UniqueConstraint(condition=models.Q(("supersedes_resolution__isnull", False)), fields=("supersedes_resolution",), name="c503_scope_res_successor_uniq"),
        ),
        migrations.AddConstraint(
            model_name="unresolvedscopeassertionresolution",
            constraint=models.CheckConstraint(condition=models.Q(("sequence_no__gte", 1)), name="c503_scope_res_seq_pos"),
        ),
        migrations.AddConstraint(
            model_name="approvalauthorityscopesourcemapping",
            constraint=models.UniqueConstraint(fields=("revision", "source_field_name", "source_json_pointer", "target_scope"), name="c503_scope_map_edge_uniq"),
        ),
        migrations.AddConstraint(
            model_name="approvalauthorityscopesourcemapping",
            constraint=models.UniqueConstraint(condition=models.Q(("supersedes_mapping__isnull", False)), fields=("supersedes_mapping",), name="c503_scope_map_successor_uniq"),
        ),
        migrations.AddConstraint(
            model_name="approvalauthorityscopesourcemappingcorrection",
            constraint=models.UniqueConstraint(fields=("mapping", "correction_sequence"), name="c503_scope_map_corr_seq_uniq"),
        ),
        migrations.AddConstraint(
            model_name="approvalauthorityscopesourcemappingcorrection",
            constraint=models.CheckConstraint(condition=models.Q(("correction_sequence__gte", 1)), name="c503_scope_map_corr_pos"),
        ),
        migrations.AddIndex(model_name="approvalauthorityscope", index=models.Index(fields=["project_id", "revision"], name="c503_scope_proj_rev_idx")),
        migrations.AddIndex(model_name="approvalauthorityscope", index=models.Index(fields=["revision", "dimension_code"], name="c503_scope_dim_idx")),
        migrations.AddIndex(model_name="unresolvedscopeassertion", index=models.Index(fields=["project_id", "revision"], name="c503_assert_proj_rev_idx")),
        migrations.AddIndex(model_name="unresolvedscopeassertion", index=models.Index(fields=["revision", "source_field_name"], name="c503_assert_source_idx")),
        migrations.AddIndex(model_name="unresolvedscopeassertionresolution", index=models.Index(fields=["project_id", "assertion"], name="c503_res_proj_assert_idx")),
        migrations.AddIndex(model_name="approvalauthorityscopesourcemapping", index=models.Index(fields=["project_id", "revision"], name="c503_map_proj_rev_idx")),
        migrations.AddIndex(model_name="approvalauthorityscopesourcemapping", index=models.Index(fields=["revision", "source_field_name"], name="c503_map_source_idx")),
        migrations.RunSQL(FORWARD_SQL, REVERSE_SQL),
        migrations.RunPython(migrations.RunPython.noop),
    ]
