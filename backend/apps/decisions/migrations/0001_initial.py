# Initial decision and frozen evidence-basis records.
import uuid

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        ("evidence", "0003_evidencesupersession"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="ReviewDecision",
            fields=[
                ("decision_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("project_id", models.UUIDField(db_index=True)),
                ("target_type", models.CharField(max_length=80)),
                ("target_record_id", models.UUIDField()),
                ("target_revision_id", models.UUIDField()),
                ("decision_kind", models.CharField(choices=[("review", "Review"), ("accept", "Accept"), ("approve", "Approve"), ("release", "Release")], max_length=16)),
                ("outcome", models.CharField(choices=[("accepted", "Accepted"), ("rejected", "Rejected"), ("conditional", "Conditional"), ("deferred", "Deferred"), ("noted", "Noted")], max_length=16)),
                ("conditions", models.TextField(blank=True)),
                ("comments", models.TextField(blank=True)),
                ("occurred_at", models.DateTimeField()),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("authority_verification_status", models.CharField(default="not_implemented", editable=False, max_length=32)),
                ("decided_by", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="aec_review_decisions", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["-recorded_at", "decision_id"]},
        ),
        migrations.CreateModel(
            name="DecisionBasisSnapshot",
            fields=[
                ("snapshot_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("captured_at", models.DateTimeField()),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("decision_snapshot", models.JSONField()),
                ("snapshot_hash", models.CharField(max_length=64)),
                ("captured_by", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="captured_decision_bases", to=settings.AUTH_USER_MODEL)),
                ("decision", models.OneToOneField(on_delete=django.db.models.deletion.PROTECT, related_name="basis_snapshot", to="decisions.reviewdecision")),
            ],
            options={"ordering": ["recorded_at", "snapshot_id"]},
        ),
        migrations.CreateModel(
            name="DecisionBasisItem",
            fields=[
                ("basis_item_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("sequence", models.PositiveIntegerField()),
                ("disposition", models.CharField(choices=[("relied_upon", "Relied upon"), ("considered_not_relied_upon", "Considered but not relied upon")], max_length=40)),
                ("disposition_reason", models.TextField(blank=True)),
                ("snapshot_data", models.JSONField()),
                ("evidence_asset", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="decision_basis_items", to="evidence.evidenceasset")),
                ("evidence_link", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="decision_basis_items", to="evidence.evidencelink")),
                ("snapshot", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="items", to="decisions.decisionbasissnapshot")),
            ],
            options={"ordering": ["sequence", "basis_item_id"]},
        ),
        migrations.AddIndex(
            model_name="reviewdecision",
            index=models.Index(fields=["project_id", "recorded_at"], name="decision_project_time_idx"),
        ),
        migrations.AddConstraint(
            model_name="decisionbasisitem",
            constraint=models.UniqueConstraint(fields=("snapshot", "sequence"), name="decision_basis_sequence_uniq"),
        ),
        migrations.AddConstraint(
            model_name="decisionbasisitem",
            constraint=models.UniqueConstraint(fields=("snapshot", "evidence_asset", "evidence_link"), name="decision_basis_asset_link_uniq"),
        ),
    ]
