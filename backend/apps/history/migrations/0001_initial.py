import uuid
from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(
            name="SourceDocument",
            fields=[
                ("document_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("project_id", models.UUIDField(db_index=True)),
                ("document_number", models.CharField(max_length=100)),
                ("title", models.CharField(max_length=255)),
                ("originator_organisation_id", models.UUIDField(blank=True, null=True)),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("created_by", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["document_number", "document_id"]},
        ),
        migrations.CreateModel(
            name="Requirement",
            fields=[
                ("requirement_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("project_id", models.UUIDField(db_index=True)),
                ("requirement_code", models.CharField(max_length=100)),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("created_by", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["requirement_code", "requirement_id"]},
        ),
        migrations.CreateModel(
            name="DocumentVersion",
            fields=[
                ("revision_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("actor_kind", models.CharField(choices=[("individual", "Individual"), ("system", "System process"), ("imported", "Imported source")], default="individual", max_length=16)),
                ("actor_display_name", models.CharField(blank=True, max_length=255)),
                ("actor_organisation_id", models.UUIDField(blank=True, null=True)),
                ("occurred_at", models.DateTimeField(blank=True, null=True)),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("time_quality", models.CharField(choices=[("exact", "Exact"), ("approximate", "Approximate"), ("date_only", "Date only"), ("unknown", "Unknown")], default="exact", max_length=16)),
                ("source_reference", models.TextField(blank=True)),
                ("project_id", models.UUIDField(db_index=True)),
                ("revision_label", models.CharField(max_length=80)),
                ("content", models.JSONField()),
                ("correction_reason", models.TextField(blank=True)),
                ("supersedes_revision_id", models.UUIDField(blank=True, null=True)),
                ("issued_at", models.DateTimeField(blank=True, null=True)),
                ("file_asset_id", models.UUIDField(blank=True, null=True)),
                ("actor", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to=settings.AUTH_USER_MODEL)),
                ("source_document", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="versions", to="history.sourcedocument")),
            ],
            options={"ordering": ["recorded_at", "revision_id"]},
        ),
        migrations.CreateModel(
            name="DocumentVersionEvent",
            fields=[
                ("event_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("actor_kind", models.CharField(choices=[("individual", "Individual"), ("system", "System process"), ("imported", "Imported source")], default="individual", max_length=16)),
                ("actor_display_name", models.CharField(blank=True, max_length=255)),
                ("actor_organisation_id", models.UUIDField(blank=True, null=True)),
                ("occurred_at", models.DateTimeField(blank=True, null=True)),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("time_quality", models.CharField(choices=[("exact", "Exact"), ("approximate", "Approximate"), ("date_only", "Date only"), ("unknown", "Unknown")], default="exact", max_length=16)),
                ("source_reference", models.TextField(blank=True)),
                ("project_id", models.UUIDField(db_index=True)),
                ("reason", models.TextField(blank=True)),
                ("event_type", models.CharField(choices=[("issued", "Issued"), ("received", "Received by project"), ("authorised_for_construction", "Authorised for construction"), ("construction_authority_revoked", "Construction authority revoked"), ("withdrawn", "Withdrawn")], max_length=40)),
                ("actor", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to=settings.AUTH_USER_MODEL)),
                ("document_version", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="history_events", to="history.documentversion")),
            ],
            options={"ordering": ["occurred_at", "recorded_at", "event_id"]},
        ),
        migrations.CreateModel(
            name="RequirementRevision",
            fields=[
                ("revision_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("actor_kind", models.CharField(choices=[("individual", "Individual"), ("system", "System process"), ("imported", "Imported source")], default="individual", max_length=16)),
                ("actor_display_name", models.CharField(blank=True, max_length=255)),
                ("actor_organisation_id", models.UUIDField(blank=True, null=True)),
                ("occurred_at", models.DateTimeField(blank=True, null=True)),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("time_quality", models.CharField(choices=[("exact", "Exact"), ("approximate", "Approximate"), ("date_only", "Date only"), ("unknown", "Unknown")], default="exact", max_length=16)),
                ("source_reference", models.TextField(blank=True)),
                ("project_id", models.UUIDField(db_index=True)),
                ("revision_label", models.CharField(max_length=80)),
                ("content", models.JSONField()),
                ("correction_reason", models.TextField(blank=True)),
                ("supersedes_revision_id", models.UUIDField(blank=True, null=True)),
                ("wording", models.TextField()),
                ("source_position", models.JSONField(blank=True, null=True)),
                ("manual_basis", models.TextField(blank=True)),
                ("actor", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to=settings.AUTH_USER_MODEL)),
                ("requirement", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="revisions", to="history.requirement")),
                ("source_document_version", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="derived_requirements", to="history.documentversion")),
            ],
            options={"ordering": ["recorded_at", "revision_id"]},
        ),
        migrations.CreateModel(
            name="RequirementDetermination",
            fields=[
                ("event_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("actor_kind", models.CharField(choices=[("individual", "Individual"), ("system", "System process"), ("imported", "Imported source")], default="individual", max_length=16)),
                ("actor_display_name", models.CharField(blank=True, max_length=255)),
                ("actor_organisation_id", models.UUIDField(blank=True, null=True)),
                ("occurred_at", models.DateTimeField(blank=True, null=True)),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("time_quality", models.CharField(choices=[("exact", "Exact"), ("approximate", "Approximate"), ("date_only", "Date only"), ("unknown", "Unknown")], default="exact", max_length=16)),
                ("source_reference", models.TextField(blank=True)),
                ("project_id", models.UUIDField(db_index=True)),
                ("reason", models.TextField(blank=True)),
                ("determination_type", models.CharField(choices=[("confirmation", "Confirmation"), ("applicability", "Applicability")], max_length=16)),
                ("outcome", models.CharField(choices=[("confirmed", "Confirmed"), ("rejected", "Rejected"), ("applicable", "Applicable"), ("not_applicable", "Not applicable"), ("conditional", "Conditional"), ("unresolved", "Unresolved")], max_length=24)),
                ("scope", models.JSONField(default=dict)),
                ("actor", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to=settings.AUTH_USER_MODEL)),
                ("requirement_revision", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="determinations", to="history.requirementrevision")),
            ],
            options={"ordering": ["occurred_at", "recorded_at", "event_id"]},
        ),
        migrations.AddConstraint(
            model_name="sourcedocument",
            constraint=models.UniqueConstraint(fields=("project_id", "document_number"), name="hist_doc_number_project_uniq"),
        ),
        migrations.AddConstraint(
            model_name="requirement",
            constraint=models.UniqueConstraint(fields=("project_id", "requirement_code"), name="hist_req_code_project_uniq"),
        ),
        migrations.AddConstraint(
            model_name="documentversion",
            constraint=models.UniqueConstraint(fields=("source_document", "revision_label"), name="hist_doc_revision_label_uniq"),
        ),
        migrations.AddConstraint(
            model_name="requirementrevision",
            constraint=models.UniqueConstraint(fields=("requirement", "revision_label"), name="hist_req_revision_label_uniq"),
        ),
        migrations.AddIndex(
            model_name="documentversionevent",
            index=models.Index(fields=["project_id", "occurred_at"], name="hist_doc_event_occur_idx"),
        ),
        migrations.AddIndex(
            model_name="requirementdetermination",
            index=models.Index(fields=["project_id", "occurred_at"], name="hist_req_det_occur_idx"),
        ),
    ]
