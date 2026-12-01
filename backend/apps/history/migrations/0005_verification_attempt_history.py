import uuid

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("history", "0004_submission_version_events"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="VerificationAttempt",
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
                ("attempt_number", models.PositiveIntegerField()),
                ("outcome", models.CharField(choices=[("verified", "Verified"), ("not_verified", "Not verified"), ("partially_verified", "Partially verified"), ("inconclusive", "Inconclusive"), ("cancelled", "Cancelled")], max_length=24)),
                ("findings", models.TextField(blank=True)),
                ("evidence_basis", models.JSONField(blank=True, default=list)),
                ("actor", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to=settings.AUTH_USER_MODEL)),
                ("action", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="verification_attempts", to="history.correctiveaction")),
                ("action_revision", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="verification_attempts", to="history.correctiveactionrevision")),
            ],
            options={
                "ordering": ["occurred_at", "recorded_at", "event_id"],
            },
        ),
        migrations.AddConstraint(
            model_name="verificationattempt",
            constraint=models.UniqueConstraint(fields=("action", "attempt_number"), name="hist_verify_attempt_number_uniq"),
        ),
        migrations.AddConstraint(
            model_name="verificationattempt",
            constraint=models.CheckConstraint(condition=models.Q(("attempt_number__gte", 1)), name="hist_verify_attempt_number_positive"),
        ),
        migrations.AddIndex(
            model_name="verificationattempt",
            index=models.Index(fields=["project_id", "occurred_at"], name="hist_verify_occur_idx"),
        ),
        migrations.AddIndex(
            model_name="verificationattempt",
            index=models.Index(fields=["action", "attempt_number"], name="hist_verify_action_num_idx"),
        ),
    ]
