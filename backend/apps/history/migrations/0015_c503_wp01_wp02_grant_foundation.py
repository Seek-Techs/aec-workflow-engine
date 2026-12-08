import uuid
from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies=[("history","0014_c5_impl_02r_membership_role_remediation"),migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations=[
      migrations.CreateModel(name="ScopeSchemaVersion",fields=[
       ("version_id",models.UUIDField(default=uuid.uuid4,editable=False,primary_key=True,serialize=False)),("schema_id",models.UUIDField(db_index=True,default=uuid.uuid4)),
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
       ("correction_reason",models.TextField(blank=True)),("holder_basis_type",models.CharField(choices=[("named_individual","Named individual"),("role","Role"),("individual_and_role","Named individual acting in role")],max_length=24)),
       ("role_reference",models.CharField(blank=True,max_length=160)),("organisation_id",models.UUIDField(blank=True,null=True)),("permitted_action",models.JSONField()),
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
       ("named_individual",models.ForeignKey(blank=True,null=True,on_delete=django.db.models.deletion.PROTECT,related_name="authority_grant_revisions",to="history.individualidentity")),
       ("predecessor",models.ForeignKey(blank=True,null=True,on_delete=django.db.models.deletion.PROTECT,related_name="successor",to="history.approvalauthorityrevision")),
       ("role_occupancy",models.ForeignKey(blank=True,null=True,on_delete=django.db.models.deletion.PROTECT,related_name="authority_grant_revisions",to="history.roleoccupancy")),
       ("scope_schema_version",models.ForeignKey(blank=True,null=True,on_delete=django.db.models.deletion.PROTECT,related_name="grant_revisions",to="history.scopeschemaversion")),
       ("source_document_version",models.ForeignKey(blank=True,null=True,on_delete=django.db.models.deletion.PROTECT,related_name="authority_grant_revisions",to="history.documentversion"))],
       options={"ordering":["recorded_at","revision_id"]}),
      migrations.AddConstraint(model_name="approvalauthorityrevision",constraint=models.UniqueConstraint(fields=("authority","revision_label"),name="c503_authority_revision_label_uniq")),
      migrations.AddConstraint(model_name="approvalauthorityrevision",constraint=models.UniqueConstraint(condition=models.Q(("predecessor__isnull",False)),fields=("predecessor",),name="c503_authority_revision_successor_uniq")),
    ]
