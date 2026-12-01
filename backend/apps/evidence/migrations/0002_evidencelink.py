# EvidenceLink relationship and withdrawal history.
import uuid
from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("evidence", "0001_initial"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="EvidenceLink",
            fields=[
                ("evidence_link_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("target_type", models.CharField(max_length=80)),
                ("target_record_id", models.UUIDField()),
                ("target_revision_id", models.UUIDField()),
                ("purpose", models.CharField(choices=[("supports", "Supports"), ("contradicts", "Contradicts"), ("context", "Context")], max_length=16)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("withdrawn_at", models.DateTimeField(blank=True, null=True)),
                ("withdrawal_reason", models.TextField(blank=True)),
                ("created_by", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="created_evidence_links", to=settings.AUTH_USER_MODEL)),
                ("evidence_asset", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="evidence_links", to="evidence.evidenceasset")),
                ("withdrawn_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="withdrawn_evidence_links", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["created_at", "evidence_link_id"]},
        ),
        migrations.AddIndex(
            model_name="evidencelink",
            index=models.Index(fields=["evidence_asset", "created_at"], name="evidlink_asset_time_idx"),
        ),
        migrations.AddIndex(
            model_name="evidencelink",
            index=models.Index(fields=["target_type", "target_record_id", "target_revision_id"], name="evidlink_target_idx"),
        ),
    ]
