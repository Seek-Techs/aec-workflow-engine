# C5-IMPL-03 corrective controls: creator attribution, schema digest and role evidence.
from django.db import migrations, models
import django.db.models.deletion


FORWARD_SQL = r"""
CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE OR REPLACE FUNCTION c503_canonical_jsonb(value jsonb) RETURNS text AS $c503$
DECLARE result text;
BEGIN
  CASE jsonb_typeof(value)
    WHEN 'object' THEN
      SELECT '{' || COALESCE(string_agg(to_json(k)::text || ':' || c503_canonical_jsonb(v), ',' ORDER BY k COLLATE "C"), '') || '}'
        INTO result FROM jsonb_each(value) AS item(k, v);
    WHEN 'array' THEN
      SELECT '[' || COALESCE(string_agg(c503_canonical_jsonb(element), ',' ORDER BY ordinal), '') || ']'
        INTO result FROM jsonb_array_elements(value) WITH ORDINALITY AS item(element, ordinal);
    ELSE
      result := value::text;
  END CASE;
  RETURN result;
END;
$c503$ LANGUAGE plpgsql IMMUTABLE STRICT;

CREATE OR REPLACE FUNCTION c503_scope_schema_digest_guard() RETURNS trigger AS $c503$
DECLARE expected_digest text;
BEGIN
  expected_digest := encode(digest(convert_to(c503_canonical_jsonb(NEW.definition), 'UTF8'), 'sha256'), 'hex');
  IF NEW.canonical_sha256 IS DISTINCT FROM expected_digest THEN
    RAISE EXCEPTION 'Scope schema canonical SHA-256 does not match the persisted definition';
  END IF;
  RETURN NEW;
END;
$c503$ LANGUAGE plpgsql;

CREATE TRIGGER c503_scope_schema_digest_guard_trg
BEFORE INSERT ON history_scopeschemaversion
FOR EACH ROW EXECUTE FUNCTION c503_scope_schema_digest_guard();

CREATE OR REPLACE FUNCTION c503_creator_attribution_integrity() RETURNS trigger AS $c503$
DECLARE
  binding_project uuid;
  binding_individual uuid;
  binding_account history_individualaccountbinding.account_user_id%TYPE;
  binding_effective_from timestamptz;
  binding_effective_until timestamptz;
  event_binding uuid;
  event_project uuid;
  event_status text;
  selected_event_sequence integer;
  latest_sequence integer;
  event_occurred timestamptz;
  event_effective timestamptz;
  event_recorded timestamptz;
  event_time_quality text;
BEGIN
  IF NEW.creator_attribution_status = 'verified_individual' THEN
    IF NEW.creator_identity_id IS NULL OR NEW.creator_account_binding_id IS NULL OR NEW.creator_binding_status_event_id IS NULL THEN
      RAISE EXCEPTION 'Verified grant creator attribution requires identity, account binding and exact status event';
    END IF;
    SELECT project_id, individual_id, account_user_id, effective_from, effective_until
      INTO binding_project, binding_individual, binding_account, binding_effective_from, binding_effective_until
      FROM history_individualaccountbinding WHERE binding_id = NEW.creator_account_binding_id;
    IF NOT FOUND OR binding_project <> NEW.project_id OR binding_individual <> NEW.creator_identity_id OR binding_account <> NEW.created_by_id THEN
      RAISE EXCEPTION 'Verified creator account binding must match project, account and individual identity';
    END IF;
    SELECT binding_id, project_id, to_status, event_sequence, occurred_at, effective_at, recorded_at, time_quality
      INTO event_binding, event_project, event_status, selected_event_sequence, event_occurred, event_effective, event_recorded, event_time_quality
      FROM history_identitybindingstatusevent WHERE event_id = NEW.creator_binding_status_event_id;
    SELECT MAX(event_sequence) INTO latest_sequence FROM history_identitybindingstatusevent WHERE binding_id = NEW.creator_account_binding_id;
    IF event_binding IS NULL OR event_binding <> NEW.creator_account_binding_id OR event_project <> NEW.project_id
       OR event_status <> 'verified' OR selected_event_sequence IS DISTINCT FROM latest_sequence
       OR event_time_quality <> 'exact' OR event_occurred IS NULL
       OR event_recorded > NEW.recorded_at OR COALESCE(event_effective, event_occurred) > NEW.recorded_at
       OR (binding_effective_from IS NOT NULL AND binding_effective_from > NEW.recorded_at)
       OR (binding_effective_until IS NOT NULL AND binding_effective_until < NEW.recorded_at) THEN
      RAISE EXCEPTION 'Verified creator attribution must reference the latest effective Verified binding event';
    END IF;
  ELSIF NEW.creator_attribution_status = 'disputed' THEN
    IF NEW.creator_identity_id IS NOT NULL OR NEW.creator_account_binding_id IS NULL OR NEW.creator_binding_status_event_id IS NULL THEN
      RAISE EXCEPTION 'Disputed creator attribution must preserve a binding and event without asserting an individual';
    END IF;
    SELECT project_id, account_user_id INTO binding_project, binding_account
      FROM history_individualaccountbinding WHERE binding_id = NEW.creator_account_binding_id;
    SELECT binding_id, project_id, to_status, event_sequence, recorded_at
      INTO event_binding, event_project, event_status, selected_event_sequence, event_recorded
      FROM history_identitybindingstatusevent WHERE event_id = NEW.creator_binding_status_event_id;
    SELECT MAX(event_sequence) INTO latest_sequence FROM history_identitybindingstatusevent WHERE binding_id = NEW.creator_account_binding_id;
    IF binding_project IS NULL OR binding_project <> NEW.project_id OR binding_account <> NEW.created_by_id
       OR event_binding <> NEW.creator_account_binding_id OR event_project <> NEW.project_id OR event_status <> 'disputed'
       OR selected_event_sequence IS DISTINCT FROM latest_sequence OR event_recorded > NEW.recorded_at THEN
      RAISE EXCEPTION 'Disputed creator attribution must reference the latest matching Disputed binding event';
    END IF;
  ELSIF NEW.creator_attribution_status = 'account_only_unverified' THEN
    IF NEW.creator_identity_id IS NOT NULL THEN
      RAISE EXCEPTION 'Account-only creator attribution cannot assert an individual identity';
    END IF;
    IF NEW.creator_account_binding_id IS NOT NULL THEN
      IF NEW.creator_binding_status_event_id IS NULL THEN
        RAISE EXCEPTION 'An unverified creator binding requires its exact status event';
      END IF;
      SELECT project_id, account_user_id INTO binding_project, binding_account
        FROM history_individualaccountbinding WHERE binding_id = NEW.creator_account_binding_id;
      SELECT binding_id, project_id, to_status, event_sequence, recorded_at
        INTO event_binding, event_project, event_status, selected_event_sequence, event_recorded
        FROM history_identitybindingstatusevent WHERE event_id = NEW.creator_binding_status_event_id;
      SELECT MAX(event_sequence) INTO latest_sequence FROM history_identitybindingstatusevent WHERE binding_id = NEW.creator_account_binding_id;
      IF binding_project IS NULL OR binding_project <> NEW.project_id OR binding_account <> NEW.created_by_id
         OR event_binding <> NEW.creator_account_binding_id OR event_project <> NEW.project_id OR event_status NOT IN ('pending', 'revoked')
         OR selected_event_sequence IS DISTINCT FROM latest_sequence OR event_recorded > NEW.recorded_at THEN
        RAISE EXCEPTION 'Unverified creator attribution must reference the latest matching Pending or Revoked event';
      END IF;
    ELSIF NEW.creator_binding_status_event_id IS NOT NULL THEN
      RAISE EXCEPTION 'Creator status event cannot be supplied without its account binding';
    END IF;
  ELSIF NEW.creator_attribution_status IN ('unknown', 'imported_source') THEN
    IF NEW.creator_identity_id IS NOT NULL OR NEW.creator_account_binding_id IS NOT NULL OR NEW.creator_binding_status_event_id IS NOT NULL THEN
      RAISE EXCEPTION 'Unknown/imported creator attribution cannot assert identity or binding references';
    END IF;
  ELSE
    RAISE EXCEPTION 'Unsupported grant creator attribution status';
  END IF;
  RETURN NEW;
END;
$c503$ LANGUAGE plpgsql;

CREATE TRIGGER c503_scope_creator_integrity_trg BEFORE INSERT ON history_scopeschemaversion
FOR EACH ROW EXECUTE FUNCTION c503_creator_attribution_integrity();
CREATE TRIGGER c503_authority_creator_integrity_trg BEFORE INSERT ON history_approvalauthority
FOR EACH ROW EXECUTE FUNCTION c503_creator_attribution_integrity();
CREATE TRIGGER c503_revision_creator_integrity_trg BEFORE INSERT ON history_approvalauthorityrevision
FOR EACH ROW EXECUTE FUNCTION c503_creator_attribution_integrity();
CREATE TRIGGER c503_holder_creator_integrity_trg BEFORE INSERT ON history_approvalauthorityholderbasis
FOR EACH ROW EXECUTE FUNCTION c503_creator_attribution_integrity();

CREATE OR REPLACE FUNCTION c503_holder_basis_strict_role_guard() RETURNS trigger AS $c503$
DECLARE grant_project uuid; role_project uuid; role_individual uuid;
BEGIN
  IF NEW.basis_type IN ('role', 'individual_and_role') AND NEW.role_occupancy_id IS NULL THEN
    RAISE EXCEPTION 'Role and combined holder bases require an exact historical RoleOccupancy reference';
  END IF;
  IF NEW.basis_type = 'role' AND NEW.named_individual_id IS NOT NULL THEN
    RAISE EXCEPTION 'A role-only holder basis cannot assert a named individual';
  END IF;
  IF NEW.basis_type = 'individual_and_role' AND NEW.named_individual_id IS NULL THEN
    RAISE EXCEPTION 'A combined holder basis requires a named individual';
  END IF;
  SELECT project_id INTO grant_project FROM history_approvalauthorityrevision WHERE revision_id = NEW.revision_id;
  IF NOT FOUND THEN RAISE EXCEPTION 'Holder basis requires a registered grant revision'; END IF;
  IF NEW.role_occupancy_id IS NOT NULL THEN
    SELECT project_id, individual_id INTO role_project, role_individual
      FROM history_roleoccupancy WHERE role_occupancy_id = NEW.role_occupancy_id;
    IF NOT FOUND OR role_project <> grant_project THEN
      RAISE EXCEPTION 'Holder RoleOccupancy must belong to the grant project';
    END IF;
    IF NEW.basis_type = 'individual_and_role' AND role_individual <> NEW.named_individual_id THEN
      RAISE EXCEPTION 'Combined holder basis must identify the same individual as the RoleOccupancy';
    END IF;
  END IF;
  RETURN NEW;
END;
$c503$ LANGUAGE plpgsql;

CREATE TRIGGER c503_holder_basis_strict_role_guard_trg
BEFORE INSERT ON history_approvalauthorityholderbasis
FOR EACH ROW EXECUTE FUNCTION c503_holder_basis_strict_role_guard();
"""

REVERSE_SQL = r"""
DROP TRIGGER IF EXISTS c503_holder_basis_strict_role_guard_trg ON history_approvalauthorityholderbasis;
DROP FUNCTION IF EXISTS c503_holder_basis_strict_role_guard();
DROP TRIGGER IF EXISTS c503_holder_creator_integrity_trg ON history_approvalauthorityholderbasis;
DROP TRIGGER IF EXISTS c503_revision_creator_integrity_trg ON history_approvalauthorityrevision;
DROP TRIGGER IF EXISTS c503_authority_creator_integrity_trg ON history_approvalauthority;
DROP TRIGGER IF EXISTS c503_scope_creator_integrity_trg ON history_scopeschemaversion;
DROP FUNCTION IF EXISTS c503_creator_attribution_integrity();
DROP TRIGGER IF EXISTS c503_scope_schema_digest_guard_trg ON history_scopeschemaversion;
DROP FUNCTION IF EXISTS c503_scope_schema_digest_guard();
DROP FUNCTION IF EXISTS c503_canonical_jsonb(jsonb);
"""

class Migration(migrations.Migration):
    dependencies = [("history", "0015_c503_wp01_wp02_grant_foundation")]
    operations = [
        migrations.AddField(model_name="scopeschemaversion", name="creator_identity",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.individualidentity")),
        migrations.AddField(model_name="scopeschemaversion", name="creator_account_binding",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.individualaccountbinding")),
        migrations.AddField(model_name="scopeschemaversion", name="creator_binding_status_event",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.identitybindingstatusevent")),
        migrations.AddField(model_name="scopeschemaversion", name="creator_attribution_status",
            field=models.CharField(choices=[("verified_individual","Verified individual"),("account_only_unverified","Account only; individual unverified"),("unknown","Unknown"),("disputed","Disputed"),("imported_source","Imported source")], default="account_only_unverified", max_length=32)),
        migrations.AddField(model_name="approvalauthority", name="creator_identity",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.individualidentity")),
        migrations.AddField(model_name="approvalauthority", name="creator_account_binding",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.individualaccountbinding")),
        migrations.AddField(model_name="approvalauthority", name="creator_binding_status_event",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.identitybindingstatusevent")),
        migrations.AddField(model_name="approvalauthority", name="creator_attribution_status",
            field=models.CharField(choices=[("verified_individual","Verified individual"),("account_only_unverified","Account only; individual unverified"),("unknown","Unknown"),("disputed","Disputed"),("imported_source","Imported source")], default="account_only_unverified", max_length=32)),
        migrations.AddField(model_name="approvalauthorityrevision", name="creator_identity",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.individualidentity")),
        migrations.AddField(model_name="approvalauthorityrevision", name="creator_account_binding",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.individualaccountbinding")),
        migrations.AddField(model_name="approvalauthorityrevision", name="creator_binding_status_event",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.identitybindingstatusevent")),
        migrations.AddField(model_name="approvalauthorityrevision", name="creator_attribution_status",
            field=models.CharField(choices=[("verified_individual","Verified individual"),("account_only_unverified","Account only; individual unverified"),("unknown","Unknown"),("disputed","Disputed"),("imported_source","Imported source")], default="account_only_unverified", max_length=32)),
        migrations.AddField(model_name="approvalauthorityholderbasis", name="creator_identity",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.individualidentity")),
        migrations.AddField(model_name="approvalauthorityholderbasis", name="creator_account_binding",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.individualaccountbinding")),
        migrations.AddField(model_name="approvalauthorityholderbasis", name="creator_binding_status_event",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.identitybindingstatusevent")),
        migrations.AddField(model_name="approvalauthorityholderbasis", name="creator_attribution_status",
            field=models.CharField(choices=[("verified_individual","Verified individual"),("account_only_unverified","Account only; individual unverified"),("unknown","Unknown"),("disputed","Disputed"),("imported_source","Imported source")], default="account_only_unverified", max_length=32)),
        migrations.RunSQL(FORWARD_SQL, REVERSE_SQL),
    ]
