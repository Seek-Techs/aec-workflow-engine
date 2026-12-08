import uuid
from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies=[("history","0014_c5_impl_02r_membership_role_remediation"),migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations=[
      migrations.CreateModel(name="ScopeSchemaVersion",fields=[
       ("version_id",models.UUIDField(default=uuid.uuid4,editable=False,primary_key=True,serialize=False)),("schema_id",models.UUIDField(db_index=True,default=uuid.uuid4,editable=False)),
       ("project_id",models.UUIDField(db_index=True)),("schema_code",models.CharField(max_length=100)),("version_label",models.CharField(max_length=80)),
       ("definition",models.JSONField()),("comparison_semantics_version",models.CharField(max_length=80)),("canonical_sha256",models.CharField(editable=False,max_length=64)),
       ("source_reference",models.TextField()),("recorded_at",models.DateTimeField(auto_now_add=True)),
       ("created_by",models.ForeignKey(on_delete=django.db.models.deletion.PROTECT,related_name="created_scope_schema_versions",to=settings.AUTH_USER_MODEL))],
       options={"ordering":["schema_code","version_label","version_id"]}),
      migrations.AddConstraint(model_name="scopeschemaversion",constraint=models.UniqueConstraint(fields=("project_id","schema_id","version_label"),name="c503_scope_schema_ver_uniq")),
      migrations.AddConstraint(model_name="scopeschemaversion",constraint=models.UniqueConstraint(fields=("project_id","schema_code","version_label"),name="c503_scope_schema_code_ver_uniq")),
      migrations.CreateModel(name="ApprovalAuthority",fields=[
       ("authority_id",models.UUIDField(default=uuid.uuid4,editable=False,primary_key=True,serialize=False)),("project_id",models.UUIDField(db_index=True)),
       ("grant_reference",models.CharField(blank=True,max_length=160)),("recorded_at",models.DateTimeField(auto_now_add=True)),
       ("created_by",models.ForeignKey(on_delete=django.db.models.deletion.PROTECT,related_name="created_approval_authorities",to=settings.AUTH_USER_MODEL))],
       options={"ordering":["recorded_at","authority_id"]}),
      migrations.AddConstraint(model_name="approvalauthority",constraint=models.UniqueConstraint(condition=models.Q(("grant_reference",""),_negated=True),fields=("project_id","grant_reference"),name="c503_authority_ref_project_uniq")),
      migrations.CreateModel(name="ApprovalAuthorityRevision",fields=[
       ("revision_id",models.UUIDField(default=uuid.uuid4,editable=False,primary_key=True,serialize=False)),("project_id",models.UUIDField(db_index=True)),("revision_label",models.CharField(max_length=80)),
       ("correction_reason",models.TextField(blank=True)),("permitted_action",models.JSONField()),
       ("matter_conditions",models.JSONField(blank=True,default=dict)),("subject_conditions",models.JSONField(blank=True,default=dict)),("limits_conditions",models.JSONField(blank=True,default=dict)),
       ("delegation_permission_stated",models.BooleanField(blank=True,null=True)),("issuer_name",models.CharField(max_length=255)),("issuer_organisation_id",models.UUIDField(blank=True,null=True)),
       ("issuer_identity_reference",models.TextField(blank=True)),("external_instrument_identity",models.CharField(blank=True,max_length=255)),("source_reference",models.TextField()),
       ("source_location",models.JSONField()),("source_wording",models.TextField(blank=True)),("validity_start_source",models.CharField(blank=True,max_length=120)),
       ("validity_end_source",models.CharField(blank=True,max_length=120)),("validity_precision",models.CharField(choices=[("date","Date"),("datetime","Date-time"),("unknown","Unknown")],default="unknown",max_length=16)),
       ("validity_timezone",models.CharField(blank=True,max_length=80)),("validity_start_boundary",models.CharField(choices=[("inclusive","Inclusive"),("exclusive","Exclusive"),("unresolved","Unresolved")],default="unresolved",max_length=16)),
       ("validity_end_boundary",models.CharField(choices=[("inclusive","Inclusive"),("exclusive","Exclusive"),("unresolved","Unresolved")],default="unresolved",max_length=16)),
       ("validity_interpretation_reference",models.TextField(blank=True)),("validity_unresolved_conditions",models.JSONField(blank=True,default=list)),("occurred_at",models.DateTimeField(blank=True,null=True)),
       ("recorded_at",models.DateTimeField(auto_now_add=True)),("authority",models.ForeignKey(on_delete=django.db.models.deletion.PROTECT,related_name="revisions",to="history.approvalauthority")),
       ("created_by",models.ForeignKey(on_delete=django.db.models.deletion.PROTECT,related_name="created_authority_grant_revisions",to=settings.AUTH_USER_MODEL)),
       ("predecessor",models.ForeignKey(blank=True,null=True,on_delete=django.db.models.deletion.PROTECT,related_name="successor",to="history.approvalauthorityrevision")),
       ("scope_schema_version",models.ForeignKey(blank=True,null=True,on_delete=django.db.models.deletion.PROTECT,related_name="grant_revisions",to="history.scopeschemaversion")),
       ("source_document_version",models.ForeignKey(blank=True,null=True,on_delete=django.db.models.deletion.PROTECT,related_name="authority_grant_revisions",to="history.documentversion"))],
       options={"ordering":["recorded_at","revision_id"]}),
      migrations.AddConstraint(model_name="approvalauthorityrevision",constraint=models.UniqueConstraint(fields=("authority","revision_label"),name="c503_authority_revision_label_uniq")),
      migrations.AddConstraint(model_name="approvalauthorityrevision",constraint=models.UniqueConstraint(condition=models.Q(("predecessor__isnull",False)),fields=("predecessor",),name="c503_authority_revision_successor_uniq")),

      migrations.CreateModel(name="ApprovalAuthorityHolderBasis",fields=[
       ("basis_id",models.UUIDField(default=uuid.uuid4,editable=False,primary_key=True,serialize=False)),
       ("basis_type",models.CharField(choices=[("named_individual","Named individual"),("role","Role"),("individual_and_role","Named individual acting in role")],max_length=24)),
       ("role_reference",models.CharField(blank=True,max_length=160)),("organisation_id",models.UUIDField(blank=True,null=True)),
       ("source_reference",models.TextField()),("source_wording",models.TextField(blank=True)),("basis_fingerprint",models.CharField(editable=False,max_length=64)),
       ("recorded_at",models.DateTimeField(auto_now_add=True)),
       ("created_by",models.ForeignKey(on_delete=django.db.models.deletion.PROTECT,related_name="created_authority_holder_bases",to=settings.AUTH_USER_MODEL)),
       ("named_individual",models.ForeignKey(blank=True,null=True,on_delete=django.db.models.deletion.PROTECT,related_name="authority_holder_bases",to="history.individualidentity")),
       ("revision",models.ForeignKey(on_delete=django.db.models.deletion.PROTECT,related_name="holder_bases",to="history.approvalauthorityrevision")),
       ("role_occupancy",models.ForeignKey(blank=True,null=True,on_delete=django.db.models.deletion.PROTECT,related_name="authority_holder_bases",to="history.roleoccupancy"))],
       options={"ordering":["recorded_at","basis_id"]}),
      migrations.AddConstraint(model_name="approvalauthorityholderbasis",constraint=models.UniqueConstraint(fields=("revision","basis_fingerprint"),name="c503_holder_basis_fingerprint_uniq")),

        migrations.RunSQL(
            sql=r"""

            CREATE OR REPLACE FUNCTION c503_scope_schema_identity_guard() RETURNS trigger AS $c503$
            BEGIN
              PERFORM pg_advisory_xact_lock(hashtextextended(NEW.project_id::text || ':' || NEW.schema_id::text, 0));
              IF EXISTS (SELECT 1 FROM history_scopeschemaversion s WHERE s.project_id=NEW.project_id AND s.schema_id=NEW.schema_id AND s.schema_code<>NEW.schema_code) THEN
                RAISE EXCEPTION 'A stable scope schema identity cannot change its schema code';
              END IF;
              RETURN NEW;
            END;
            $c503$ LANGUAGE plpgsql;
            CREATE TRIGGER c503_scope_schema_identity_guard_trg BEFORE INSERT ON history_scopeschemaversion
            FOR EACH ROW EXECUTE FUNCTION c503_scope_schema_identity_guard();
            CREATE OR REPLACE FUNCTION c503_grant_project_integrity() RETURNS trigger AS $c503$
            DECLARE p_project uuid; s_project uuid; d_project uuid; r_project uuid; pred_authority uuid; pred_project uuid;
            BEGIN
              SELECT project_id INTO p_project FROM history_approvalauthority WHERE authority_id = NEW.authority_id;
              IF NOT FOUND OR p_project <> NEW.project_id THEN RAISE EXCEPTION 'Grant revision must share project with authority identity'; END IF;
              IF NEW.scope_schema_version_id IS NOT NULL THEN
                SELECT project_id INTO s_project FROM history_scopeschemaversion WHERE version_id = NEW.scope_schema_version_id;
                IF NOT FOUND OR s_project <> NEW.project_id THEN RAISE EXCEPTION 'Pinned scope schema must share project'; END IF;
              END IF;
              IF NEW.source_document_version_id IS NOT NULL THEN
                SELECT project_id INTO d_project FROM history_documentversion WHERE revision_id = NEW.source_document_version_id;
                IF NOT FOUND OR d_project <> NEW.project_id THEN RAISE EXCEPTION 'Source document version must share project'; END IF;
              END IF;
              IF NEW.predecessor_id IS NOT NULL THEN
                SELECT authority_id, project_id INTO pred_authority, pred_project FROM history_approvalauthorityrevision WHERE revision_id = NEW.predecessor_id;
                IF NOT FOUND OR pred_authority <> NEW.authority_id OR pred_project <> NEW.project_id THEN
                  RAISE EXCEPTION 'Revision predecessor must belong to same authority and project';
                END IF;
                IF NEW.predecessor_id = NEW.revision_id OR COALESCE(NEW.correction_reason, '') = '' THEN
                  RAISE EXCEPTION 'Invalid revision predecessor or missing correction reason';
                END IF;
                PERFORM pg_advisory_xact_lock(hashtextextended(NEW.authority_id::text, 0));
                IF EXISTS (
                  WITH RECURSIVE chain(revision_id, predecessor_id) AS (
                    SELECT revision_id, predecessor_id FROM history_approvalauthorityrevision WHERE revision_id = NEW.predecessor_id
                    UNION ALL
                    SELECT r.revision_id, r.predecessor_id FROM history_approvalauthorityrevision r
                    JOIN chain c ON r.revision_id = c.predecessor_id
                  )
                  SELECT 1 FROM chain WHERE revision_id = NEW.revision_id
                ) THEN RAISE EXCEPTION 'Grant revision lineage cannot contain a cycle'; END IF;
              END IF;
              RETURN NEW;
            END;
            $c503$ LANGUAGE plpgsql;
            CREATE TRIGGER c503_grant_project_integrity_trg BEFORE INSERT ON history_approvalauthorityrevision
            FOR EACH ROW EXECUTE FUNCTION c503_grant_project_integrity();

            CREATE OR REPLACE FUNCTION c503_immutable_record() RETURNS trigger AS $c503$
            BEGIN RAISE EXCEPTION 'C5-IMPL-03 grant foundation records are immutable'; END;
            $c503$ LANGUAGE plpgsql;
            CREATE TRIGGER c503_scope_schema_immutable_trg BEFORE UPDATE OR DELETE ON history_scopeschemaversion
            FOR EACH ROW EXECUTE FUNCTION c503_immutable_record();
            CREATE TRIGGER c503_authority_immutable_trg BEFORE UPDATE OR DELETE ON history_approvalauthority
            FOR EACH ROW EXECUTE FUNCTION c503_immutable_record();
            CREATE TRIGGER c503_authority_revision_immutable_trg BEFORE UPDATE OR DELETE ON history_approvalauthorityrevision
            FOR EACH ROW EXECUTE FUNCTION c503_immutable_record();

            CREATE OR REPLACE FUNCTION c503_holder_basis_integrity() RETURNS trigger AS $c503$
            DECLARE p_project uuid; r_project uuid; r_individual uuid;
            BEGIN
              SELECT project_id INTO p_project FROM history_approvalauthorityrevision WHERE revision_id=NEW.revision_id;
              IF NOT FOUND THEN RAISE EXCEPTION 'Holder basis requires a registered grant revision'; END IF;
              IF NEW.role_occupancy_id IS NOT NULL THEN
                SELECT project_id, individual_id INTO r_project, r_individual FROM history_roleoccupancy WHERE role_occupancy_id=NEW.role_occupancy_id;
                IF NOT FOUND OR r_project <> p_project THEN RAISE EXCEPTION 'Holder role occupancy must share grant project'; END IF;
                IF NEW.basis_type='individual_and_role' AND r_individual <> NEW.named_individual_id THEN
                  RAISE EXCEPTION 'Combined holder basis must identify the role occupant as the named individual';
                END IF;
              END IF;
              RETURN NEW;
            END;
            $c503$ LANGUAGE plpgsql;
            CREATE TRIGGER c503_holder_basis_integrity_trg BEFORE INSERT ON history_approvalauthorityholderbasis
            FOR EACH ROW EXECUTE FUNCTION c503_holder_basis_integrity();
            CREATE TRIGGER c503_holder_basis_immutable_trg BEFORE UPDATE OR DELETE ON history_approvalauthorityholderbasis
            FOR EACH ROW EXECUTE FUNCTION c503_immutable_record();
            """,
            reverse_sql=r"""
            DROP TRIGGER IF EXISTS c503_holder_basis_immutable_trg ON history_approvalauthorityholderbasis;
            DROP TRIGGER IF EXISTS c503_holder_basis_integrity_trg ON history_approvalauthorityholderbasis;
            DROP FUNCTION IF EXISTS c503_holder_basis_integrity();
            DROP TRIGGER IF EXISTS c503_scope_schema_identity_guard_trg ON history_scopeschemaversion;
            DROP FUNCTION IF EXISTS c503_scope_schema_identity_guard();
            DROP TRIGGER IF EXISTS c503_authority_revision_immutable_trg ON history_approvalauthorityrevision;
            DROP TRIGGER IF EXISTS c503_authority_immutable_trg ON history_approvalauthority;
            DROP TRIGGER IF EXISTS c503_scope_schema_immutable_trg ON history_scopeschemaversion;
            DROP FUNCTION IF EXISTS c503_immutable_record();
            DROP TRIGGER IF EXISTS c503_grant_project_integrity_trg ON history_approvalauthorityrevision;
            DROP FUNCTION IF EXISTS c503_grant_project_integrity();
            """,
        ),
    ]
