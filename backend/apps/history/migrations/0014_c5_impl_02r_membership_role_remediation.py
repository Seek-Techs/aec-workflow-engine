# C5-IMPL-02.R — time precision, actor context, supersession and DB integrity.
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models
import uuid


FORWARD_SQL = r"""
CREATE OR REPLACE FUNCTION history_c5_role_occupancy_integrity() RETURNS trigger AS $$
DECLARE m_project uuid; m_individual uuid;
BEGIN
  IF NEW.membership_id IS NOT NULL THEN
    SELECT project_id, individual_id INTO m_project, m_individual
      FROM history_projectmembership WHERE membership_id = NEW.membership_id;
    IF NOT FOUND OR m_project <> NEW.project_id OR m_individual <> NEW.individual_id THEN
      RAISE EXCEPTION 'RoleOccupancy membership must match project and individual';
    END IF;
  END IF;
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;
CREATE TRIGGER history_c5_role_occupancy_integrity_trg
BEFORE INSERT OR UPDATE ON history_roleoccupancy
FOR EACH ROW EXECUTE FUNCTION history_c5_role_occupancy_integrity();

CREATE OR REPLACE FUNCTION history_c5_membership_event_integrity() RETURNS trigger AS $$
DECLARE p_project uuid;
BEGIN
  SELECT project_id INTO p_project FROM history_projectmembership WHERE membership_id = NEW.membership_id;
  IF NOT FOUND OR p_project <> NEW.project_id THEN
    RAISE EXCEPTION 'ProjectMembershipEvent must share its parent project';
  END IF;
  IF NEW.actor_attribution_status = 'verified_individual' AND NEW.actor_account_binding_id IS NULL THEN
    RAISE EXCEPTION 'Verified membership event actor requires an account binding';
  END IF;
  IF NEW.actor_attribution_status <> 'verified_individual' AND NEW.actor_identity_id IS NOT NULL THEN
    RAISE EXCEPTION 'Unverified membership event actor cannot assert a stable individual identity';
  END IF;
  IF NEW.actor_account_binding_id IS NOT NULL THEN
    IF NEW.actor_attribution_status = 'verified_individual' THEN
      IF NOT EXISTS (
        SELECT 1 FROM history_individualaccountbinding b
        WHERE b.binding_id = NEW.actor_account_binding_id
          AND b.project_id = NEW.project_id
          AND b.individual_id = NEW.actor_identity_id
          AND b.account_user_id = NEW.actor_id
      ) THEN
        RAISE EXCEPTION 'Verified membership actor binding must match project, account and individual';
      END IF;
    ELSIF NOT EXISTS (
      SELECT 1 FROM history_individualaccountbinding b
      WHERE b.binding_id = NEW.actor_account_binding_id
        AND b.project_id = NEW.project_id
        AND b.account_user_id = NEW.actor_id
    ) THEN
      RAISE EXCEPTION 'Unverified membership actor binding context must match project and account';
    END IF;
  END IF;
  IF NEW.event_type = 'superseded' THEN
    IF NEW.supersession_id IS NULL OR NOT EXISTS (
      SELECT 1 FROM history_projectmembershipsupersession s
      WHERE s.supersession_id = NEW.supersession_id AND s.predecessor_id = NEW.membership_id
    ) THEN
      RAISE EXCEPTION 'Superseded membership event requires its exact predecessor relationship';
    END IF;
  ELSIF NEW.supersession_id IS NOT NULL THEN
    RAISE EXCEPTION 'Membership supersession relation is valid only for superseded event';
  END IF;
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;
CREATE TRIGGER history_c5_membership_event_integrity_trg
BEFORE INSERT OR UPDATE ON history_projectmembershipevent
FOR EACH ROW EXECUTE FUNCTION history_c5_membership_event_integrity();

CREATE OR REPLACE FUNCTION history_c5_role_event_integrity() RETURNS trigger AS $$
DECLARE p_project uuid;
BEGIN
  SELECT project_id INTO p_project FROM history_roleoccupancy WHERE role_occupancy_id = NEW.role_occupancy_id;
  IF NOT FOUND OR p_project <> NEW.project_id THEN
    RAISE EXCEPTION 'RoleOccupancyEvent must share its parent project';
  END IF;
  IF NEW.actor_attribution_status = 'verified_individual' AND NEW.actor_account_binding_id IS NULL THEN
    RAISE EXCEPTION 'Verified role event actor requires an account binding';
  END IF;
  IF NEW.actor_attribution_status <> 'verified_individual' AND NEW.actor_identity_id IS NOT NULL THEN
    RAISE EXCEPTION 'Unverified role event actor cannot assert a stable individual identity';
  END IF;
  IF NEW.actor_account_binding_id IS NOT NULL THEN
    IF NEW.actor_attribution_status = 'verified_individual' THEN
      IF NOT EXISTS (
        SELECT 1 FROM history_individualaccountbinding b
        WHERE b.binding_id = NEW.actor_account_binding_id
          AND b.project_id = NEW.project_id
          AND b.individual_id = NEW.actor_identity_id
          AND b.account_user_id = NEW.actor_id
      ) THEN
        RAISE EXCEPTION 'Verified role actor binding must match project, account and individual';
      END IF;
    ELSIF NOT EXISTS (
      SELECT 1 FROM history_individualaccountbinding b
      WHERE b.binding_id = NEW.actor_account_binding_id
        AND b.project_id = NEW.project_id
        AND b.account_user_id = NEW.actor_id
    ) THEN
      RAISE EXCEPTION 'Unverified role actor binding context must match project and account';
    END IF;
  END IF;
  IF NEW.event_type = 'superseded' THEN
    IF NEW.supersession_id IS NULL OR NOT EXISTS (
      SELECT 1 FROM history_roleoccupancysupersession s
      WHERE s.supersession_id = NEW.supersession_id AND s.predecessor_id = NEW.role_occupancy_id
    ) THEN
      RAISE EXCEPTION 'Superseded role event requires its exact predecessor relationship';
    END IF;
  ELSIF NEW.supersession_id IS NOT NULL THEN
    RAISE EXCEPTION 'Role supersession relation is valid only for superseded event';
  END IF;
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;
CREATE TRIGGER history_c5_role_event_integrity_trg
BEFORE INSERT OR UPDATE ON history_roleoccupancyevent
FOR EACH ROW EXECUTE FUNCTION history_c5_role_event_integrity();

CREATE OR REPLACE FUNCTION history_c5_membership_supersession_integrity() RETURNS trigger AS $$
DECLARE p_project uuid; p_individual uuid; s_project uuid; s_individual uuid;
BEGIN
  SELECT project_id, individual_id INTO p_project, p_individual
    FROM history_projectmembership WHERE membership_id = NEW.predecessor_id;
  SELECT project_id, individual_id INTO s_project, s_individual
    FROM history_projectmembership WHERE membership_id = NEW.successor_id;
  IF NOT FOUND OR p_project <> NEW.project_id OR s_project <> NEW.project_id OR p_individual <> s_individual THEN
    RAISE EXCEPTION 'Membership supersession must preserve project and individual';
  END IF;
  IF EXISTS (
    WITH RECURSIVE successor_chain(node_id) AS (
      SELECT NEW.successor_id
      UNION
      SELECT s.successor_id
      FROM history_projectmembershipsupersession s
      JOIN successor_chain chain ON s.predecessor_id = chain.node_id
      WHERE s.supersession_id <> NEW.supersession_id
    )
    SELECT 1 FROM successor_chain WHERE node_id = NEW.predecessor_id
  ) THEN
    RAISE EXCEPTION 'Membership supersession cannot create a cycle';
  END IF;
  IF NEW.actor_attribution_status <> 'verified_individual' AND NEW.actor_identity_id IS NOT NULL THEN
    RAISE EXCEPTION 'Unverified membership supersession actor cannot assert an individual identity';
  END IF;
  IF NEW.actor_attribution_status = 'verified_individual' AND NOT EXISTS (
    SELECT 1 FROM history_individualaccountbinding b
    WHERE b.binding_id = NEW.actor_account_binding_id AND b.project_id = NEW.project_id
      AND b.individual_id = NEW.actor_identity_id AND b.account_user_id = NEW.actor_id
  ) THEN
    RAISE EXCEPTION 'Verified membership supersession actor requires a matching account binding';
  END IF;
  IF NEW.actor_attribution_status <> 'verified_individual' AND NEW.actor_account_binding_id IS NOT NULL
     AND NOT EXISTS (
       SELECT 1 FROM history_individualaccountbinding b
       WHERE b.binding_id = NEW.actor_account_binding_id AND b.project_id = NEW.project_id
         AND b.account_user_id = NEW.actor_id
     ) THEN
    RAISE EXCEPTION 'Unverified membership supersession binding context must match project and account';
  END IF;
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;
CREATE TRIGGER history_c5_membership_supersession_integrity_trg
BEFORE INSERT OR UPDATE ON history_projectmembershipsupersession
FOR EACH ROW EXECUTE FUNCTION history_c5_membership_supersession_integrity();

CREATE OR REPLACE FUNCTION history_c5_role_supersession_integrity() RETURNS trigger AS $$
DECLARE p_project uuid; p_individual uuid; s_project uuid; s_individual uuid;
BEGIN
  SELECT project_id, individual_id INTO p_project, p_individual
    FROM history_roleoccupancy WHERE role_occupancy_id = NEW.predecessor_id;
  SELECT project_id, individual_id INTO s_project, s_individual
    FROM history_roleoccupancy WHERE role_occupancy_id = NEW.successor_id;
  IF NOT FOUND OR p_project <> NEW.project_id OR s_project <> NEW.project_id OR p_individual <> s_individual THEN
    RAISE EXCEPTION 'Role supersession must preserve project and individual';
  END IF;
  IF EXISTS (
    WITH RECURSIVE successor_chain(node_id) AS (
      SELECT NEW.successor_id
      UNION
      SELECT s.successor_id
      FROM history_roleoccupancysupersession s
      JOIN successor_chain chain ON s.predecessor_id = chain.node_id
      WHERE s.supersession_id <> NEW.supersession_id
    )
    SELECT 1 FROM successor_chain WHERE node_id = NEW.predecessor_id
  ) THEN
    RAISE EXCEPTION 'Role supersession cannot create a cycle';
  END IF;
  IF NEW.actor_attribution_status <> 'verified_individual' AND NEW.actor_identity_id IS NOT NULL THEN
    RAISE EXCEPTION 'Unverified role supersession actor cannot assert an individual identity';
  END IF;
  IF NEW.actor_attribution_status = 'verified_individual' AND NOT EXISTS (
    SELECT 1 FROM history_individualaccountbinding b
    WHERE b.binding_id = NEW.actor_account_binding_id AND b.project_id = NEW.project_id
      AND b.individual_id = NEW.actor_identity_id AND b.account_user_id = NEW.actor_id
  ) THEN
    RAISE EXCEPTION 'Verified role supersession actor requires a matching account binding';
  END IF;
  IF NEW.actor_attribution_status <> 'verified_individual' AND NEW.actor_account_binding_id IS NOT NULL
     AND NOT EXISTS (
       SELECT 1 FROM history_individualaccountbinding b
       WHERE b.binding_id = NEW.actor_account_binding_id AND b.project_id = NEW.project_id
         AND b.account_user_id = NEW.actor_id
     ) THEN
    RAISE EXCEPTION 'Unverified role supersession binding context must match project and account';
  END IF;
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;
CREATE TRIGGER history_c5_role_supersession_integrity_trg
BEFORE INSERT OR UPDATE ON history_roleoccupancysupersession
FOR EACH ROW EXECUTE FUNCTION history_c5_role_supersession_integrity();

CREATE OR REPLACE FUNCTION history_c5_membership_identity_guard() RETURNS trigger AS $$
BEGIN
  IF NEW.project_id IS DISTINCT FROM OLD.project_id OR NEW.individual_id IS DISTINCT FROM OLD.individual_id THEN
    RAISE EXCEPTION 'ProjectMembership project and individual identity are immutable';
  END IF;
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;
CREATE TRIGGER history_c5_membership_identity_guard_trg
BEFORE UPDATE OF project_id, individual_id ON history_projectmembership
FOR EACH ROW EXECUTE FUNCTION history_c5_membership_identity_guard();

CREATE OR REPLACE FUNCTION history_c5_role_identity_guard() RETURNS trigger AS $$
BEGIN
  IF NEW.project_id IS DISTINCT FROM OLD.project_id
     OR NEW.individual_id IS DISTINCT FROM OLD.individual_id
     OR NEW.membership_id IS DISTINCT FROM OLD.membership_id THEN
    RAISE EXCEPTION 'RoleOccupancy project, individual and membership context are immutable';
  END IF;
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;
CREATE TRIGGER history_c5_role_identity_guard_trg
BEFORE UPDATE OF project_id, individual_id, membership_id ON history_roleoccupancy
FOR EACH ROW EXECUTE FUNCTION history_c5_role_identity_guard();

CREATE OR REPLACE FUNCTION history_c5_account_binding_identity_guard() RETURNS trigger AS $$
BEGIN
  IF NEW.project_id IS DISTINCT FROM OLD.project_id
     OR NEW.individual_id IS DISTINCT FROM OLD.individual_id
     OR NEW.account_user_id IS DISTINCT FROM OLD.account_user_id
     OR NEW.account_provider IS DISTINCT FROM OLD.account_provider
     OR NEW.account_subject IS DISTINCT FROM OLD.account_subject THEN
    RAISE EXCEPTION 'IndividualAccountBinding identity and account subject are immutable';
  END IF;
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;
CREATE TRIGGER history_c5_account_binding_identity_guard_trg
BEFORE UPDATE OF project_id, individual_id, account_user_id, account_provider, account_subject
ON history_individualaccountbinding
FOR EACH ROW EXECUTE FUNCTION history_c5_account_binding_identity_guard();
"""

REVERSE_SQL = r"""
DROP TRIGGER IF EXISTS history_c5_role_supersession_integrity_trg ON history_roleoccupancysupersession;
DROP FUNCTION IF EXISTS history_c5_role_supersession_integrity();
DROP TRIGGER IF EXISTS history_c5_membership_supersession_integrity_trg ON history_projectmembershipsupersession;
DROP FUNCTION IF EXISTS history_c5_membership_supersession_integrity();
DROP TRIGGER IF EXISTS history_c5_role_event_integrity_trg ON history_roleoccupancyevent;
DROP FUNCTION IF EXISTS history_c5_role_event_integrity();
DROP TRIGGER IF EXISTS history_c5_membership_event_integrity_trg ON history_projectmembershipevent;
DROP FUNCTION IF EXISTS history_c5_membership_event_integrity();
DROP TRIGGER IF EXISTS history_c5_account_binding_identity_guard_trg ON history_individualaccountbinding;
DROP FUNCTION IF EXISTS history_c5_account_binding_identity_guard();
DROP TRIGGER IF EXISTS history_c5_role_identity_guard_trg ON history_roleoccupancy;
DROP FUNCTION IF EXISTS history_c5_role_identity_guard();
DROP TRIGGER IF EXISTS history_c5_membership_identity_guard_trg ON history_projectmembership;
DROP FUNCTION IF EXISTS history_c5_membership_identity_guard();
DROP TRIGGER IF EXISTS history_c5_role_occupancy_integrity_trg ON history_roleoccupancy;
DROP FUNCTION IF EXISTS history_c5_role_occupancy_integrity();
"""


class Migration(migrations.Migration):
    dependencies = [
        ("history", "0013_c5_membership_role_history"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="ProjectMembershipSupersession",
            fields=[
                ("supersession_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("project_id", models.UUIDField(db_index=True)),
                ("reason", models.TextField()),
                ("source_reference", models.TextField(blank=True)),
                ("source_reuse_declaration", models.TextField(blank=True, default="")),
                ("occurred_at", models.DateTimeField(blank=True, null=True)),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("time_quality", models.CharField(choices=[("exact", "Exact"), ("approximate", "Approximate"), ("date_only", "Date only"), ("unknown", "Unknown")], default="exact", max_length=16)),
                ("actor", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to=settings.AUTH_USER_MODEL)),
                ("actor_identity", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.individualidentity")),
                ("actor_account_binding", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.individualaccountbinding")),
                ("actor_attribution_status", models.CharField(default="account_only_unverified", max_length=32)),
                ("source_time_context", models.JSONField(blank=True, default=dict)),
                ("predecessor", models.OneToOneField(on_delete=django.db.models.deletion.PROTECT, related_name="supersession_as_predecessor", to="history.projectmembership")),
                ("successor", models.OneToOneField(on_delete=django.db.models.deletion.PROTECT, related_name="supersession_as_successor", to="history.projectmembership")),
            ],
        ),
        migrations.CreateModel(
            name="RoleOccupancySupersession",
            fields=[
                ("supersession_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("project_id", models.UUIDField(db_index=True)),
                ("reason", models.TextField()),
                ("source_reference", models.TextField(blank=True)),
                ("source_reuse_declaration", models.TextField(blank=True, default="")),
                ("occurred_at", models.DateTimeField(blank=True, null=True)),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("time_quality", models.CharField(choices=[("exact", "Exact"), ("approximate", "Approximate"), ("date_only", "Date only"), ("unknown", "Unknown")], default="exact", max_length=16)),
                ("actor", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to=settings.AUTH_USER_MODEL)),
                ("actor_identity", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.individualidentity")),
                ("actor_account_binding", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.individualaccountbinding")),
                ("actor_attribution_status", models.CharField(default="account_only_unverified", max_length=32)),
                ("source_time_context", models.JSONField(blank=True, default=dict)),
                ("predecessor", models.OneToOneField(on_delete=django.db.models.deletion.PROTECT, related_name="supersession_as_predecessor", to="history.roleoccupancy")),
                ("successor", models.OneToOneField(on_delete=django.db.models.deletion.PROTECT, related_name="supersession_as_successor", to="history.roleoccupancy")),
            ],
        ),
        migrations.AddField(
            model_name="projectmembershipevent", name="effective_time_quality",
            field=models.CharField(blank=True, default="", max_length=16, choices=[("exact", "Exact"), ("approximate", "Approximate"), ("date_only", "Date only"), ("unknown", "Unknown")]),
        ),
        migrations.AddField(
            model_name="roleoccupancyevent", name="effective_time_quality",
            field=models.CharField(blank=True, default="", max_length=16, choices=[("exact", "Exact"), ("approximate", "Approximate"), ("date_only", "Date only"), ("unknown", "Unknown")]),
        ),
        migrations.AddField(
            model_name="projectmembershipevent", name="actor_identity",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.individualidentity"),
        ),
        migrations.AddField(
            model_name="roleoccupancyevent", name="actor_identity",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.individualidentity"),
        ),
        migrations.AddField(
            model_name="projectmembershipevent", name="actor_account_binding",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.individualaccountbinding"),
        ),
        migrations.AddField(
            model_name="roleoccupancyevent", name="actor_account_binding",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.individualaccountbinding"),
        ),
        migrations.AddField(
            model_name="projectmembershipevent", name="actor_attribution_status",
            field=models.CharField(default="account_only_unverified", max_length=32, choices=[("verified_individual", "Verified individual"), ("account_only_unverified", "Account only; individual unverified"), ("unknown", "Unknown"), ("disputed", "Disputed"), ("system", "System"), ("imported_source", "Imported source")]),
        ),
        migrations.AddField(
            model_name="roleoccupancyevent", name="actor_attribution_status",
            field=models.CharField(default="account_only_unverified", max_length=32, choices=[("verified_individual", "Verified individual"), ("account_only_unverified", "Account only; individual unverified"), ("unknown", "Unknown"), ("disputed", "Disputed"), ("system", "System"), ("imported_source", "Imported source")]),
        ),
        migrations.AddField(
            model_name="projectmembershipevent", name="source_reuse_declaration",
            field=models.TextField(blank=True, default=""),
        ),
        migrations.AddField(
            model_name="roleoccupancyevent", name="source_reuse_declaration",
            field=models.TextField(blank=True, default=""),
        ),
        migrations.AddField(
            model_name="projectmembershipevent", name="supersession",
            field=models.OneToOneField(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="lifecycle_event", to="history.projectmembershipsupersession"),
        ),
        migrations.AddField(
            model_name="roleoccupancyevent", name="supersession",
            field=models.OneToOneField(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="lifecycle_event", to="history.roleoccupancysupersession"),
        ),
        migrations.RunSQL(FORWARD_SQL, REVERSE_SQL),
    ]
