import uuid
from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("history", "0003_submission_review_response_history"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="SubmissionVersionEvent",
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
                ("event_type", models.CharField(choices=[("received_by_project", "Received by project"), ("returned_for_revision", "Returned for revision"), ("accepted_for_review", "Accepted for review"), ("withdrawn", "Withdrawn")], max_length=32)),
                ("actor", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to=settings.AUTH_USER_MODEL)),
                ("submission_version", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="lifecycle_events", to="history.submissionversion")),
            ],
            options={"ordering": ["occurred_at", "recorded_at", "event_id"]},
        ),
        migrations.AddIndex(
            model_name="submissionversionevent",
            index=models.Index(fields=["project_id", "occurred_at"], name="hist_sub_event_occur_idx"),
        ),
    ]
