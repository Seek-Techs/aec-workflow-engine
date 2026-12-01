import uuid

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("history", "0005_verification_attempt_history"),
        ("evidence", "0004_evidencelinkwithdrawal"),
    ]

    operations = [
        migrations.CreateModel(
            name="VerificationAttemptEvidence",
            fields=[
                ("verification_attempt_evidence_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("disposition", models.CharField(max_length=32)),
                ("captured_at", models.DateTimeField(auto_now_add=True)),
                ("link_created_at_snapshot", models.DateTimeField()),
                ("link_created_by_snapshot", models.CharField(blank=True, max_length=64)),
                ("link_target_type_snapshot", models.CharField(max_length=80)),
                ("link_target_record_id_snapshot", models.UUIDField()),
                ("link_target_revision_id_snapshot", models.UUIDField()),
                ("link_purpose_snapshot", models.CharField(max_length=16)),
                ("link_withdrawn_at_snapshot", models.DateTimeField(blank=True, null=True)),
                ("link_withdrawn_by_snapshot", models.CharField(blank=True, max_length=64)),
                ("link_withdrawal_reason_snapshot", models.TextField(blank=True)),
                ("link_withdrawal_event_id_snapshot", models.UUIDField(blank=True, null=True)),
                ("link_withdrawal_event_occurred_at_snapshot", models.DateTimeField(blank=True, null=True)),
                ("link_withdrawal_event_recorded_at_snapshot", models.DateTimeField(blank=True, null=True)),
                ("link_withdrawal_event_actor_snapshot", models.CharField(blank=True, max_length=255)),
                ("asset_uploaded_at_snapshot", models.DateTimeField()),
                ("asset_file_name_snapshot", models.CharField(max_length=255)),
                ("asset_media_type_snapshot", models.CharField(max_length=127)),
                ("asset_file_size_snapshot", models.PositiveBigIntegerField()),
                ("asset_content_hash_snapshot", models.CharField(max_length=64)),
                ("asset_storage_key_snapshot", models.CharField(blank=True, max_length=512)),
                ("supersession_event_id_snapshot", models.UUIDField(blank=True, null=True)),
                ("supersession_occurred_at_snapshot", models.DateTimeField(blank=True, null=True)),
                ("supersession_recorded_at_snapshot", models.DateTimeField(blank=True, null=True)),
                ("replacement_asset_id_snapshot", models.UUIDField(blank=True, null=True)),
                ("replacement_content_hash_snapshot", models.CharField(blank=True, max_length=64)),
                ("attempt", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="evidence_items", to="history.verificationattempt")),
                ("evidence_asset", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="verification_basis_items", to="evidence.evidenceasset")),
                ("evidence_link", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="verification_basis_items", to="evidence.evidencelink")),
            ],
            options={"ordering": ["captured_at", "verification_attempt_evidence_id"]},
        ),
        migrations.AddConstraint(
            model_name="verificationattemptevidence",
            constraint=models.UniqueConstraint(fields=("attempt", "evidence_link"), name="hist_verify_evidence_link_uniq"),
        ),
        migrations.AddIndex(
            model_name="verificationattemptevidence",
            index=models.Index(fields=["attempt", "captured_at"], name="hist_verify_ev_time_idx"),
        ),
    ]
