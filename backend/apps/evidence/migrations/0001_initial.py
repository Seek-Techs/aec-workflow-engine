# Initial evidence asset schema for Milestone 1.
import uuid
from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
import apps.evidence.models

class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(
            name="EvidenceAsset",
            fields=[
                ("evidence_asset_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("project_id", models.UUIDField(db_index=True)),
                ("file", models.FileField(max_length=512, upload_to=apps.evidence.models.evidence_upload_path)),
                ("file_name", models.CharField(max_length=255)),
                ("media_type", models.CharField(default="application/octet-stream", max_length=127)),
                ("file_size", models.PositiveBigIntegerField()),
                ("storage_object_key", models.CharField(blank=True, max_length=512)),
                ("content_hash", models.CharField(db_index=True, max_length=64)),
                ("captured_at", models.DateTimeField(blank=True, null=True)),
                ("source_device_or_import_method", models.TextField(blank=True)),
                ("provenance_trust_level", models.CharField(
                    choices=[("unknown", "Unknown"), ("self_reported", "Self-reported"),
                             ("independently_verified", "Independently verified")],
                    default="unknown", max_length=32)),
                ("uploaded_at", models.DateTimeField(auto_now_add=True)),
                ("uploaded_by", models.ForeignKey(
                    on_delete=django.db.models.deletion.PROTECT,
                    related_name="uploaded_evidence_assets", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["-uploaded_at", "evidence_asset_id"]},
        ),
        migrations.AddIndex(
            model_name="evidenceasset",
            index=models.Index(fields=["project_id", "uploaded_at"], name="evidence_project_time_idx"),
        ),
    ]
