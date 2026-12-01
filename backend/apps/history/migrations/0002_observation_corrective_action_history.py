import uuid
from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


ACTOR_KIND_CHOICES = [
    ("individual", "Individual"),
    ("system", "System process"),
    ("imported", "Imported source"),
]
TIME_QUALITY_CHOICES = [
    ("exact", "Exact"),
    ("approximate", "Approximate"),
    ("date_only", "Date only"),
    ("unknown", "Unknown"),
]


class Migration(migrations.Migration):
    dependencies = [
        ("history", "0001_initial"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Observation",
            fields=[
                ("observation_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("project_id", models.UUIDField(db_index=True)),
                ("observation_code", models.CharField(max_length=100)),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("created_by", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["observation_code", "observation_id"]},
        ),
        migrations.CreateModel(
            name="CorrectiveAction",
            fields=[
                ("action_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("project_id", models.UUIDField(db_index=True)),
                ("action_code", models.CharField(max_length=100)),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("created_by", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to=settings.AUTH_USER_MODEL)),
                ("observation", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="corrective_actions", to="history.observation")),
            ],
            options={"ordering": ["action_code", "action_id"]},
        ),
        migrations.CreateModel(
            name="ObservationRevision",
            fields=[
                ("revision_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("actor_kind", models.CharField(choices=ACTOR_KIND_CHOICES, default="individual", max_length=16)),
                ("actor_display_name", models.CharField(blank=True, max_length=255)),
                ("actor_organisation_id", models.UUIDField(blank=True, null=True)),
                ("occurred_at", models.DateTimeField(blank=True, null=True)),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("time_quality", models.CharField(choices=TIME_QUALITY_CHOICES, default="exact", max_length=16)),
                ("source_reference", models.TextField(blank=True)),
                ("project_id", models.UUIDField(db_index=True)),
                ("revision_label", models.CharField(max_length=80)),
                ("correction_reason", models.TextField(blank=True)),
                ("supersedes_revision_id", models.UUIDField(blank=True, null=True)),
                ("description", models.TextField()),
                ("severity", models.CharField(blank=True, max_length=32)),
                ("location_reference", models.TextField(blank=True)),
                ("actor", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to=settings.AUTH_USER_MODEL)),
                ("observation", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="revisions", to="history.observation")),
                ("requirement_revision", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="observation_revisions", to="history.requirementrevision")),
            ],
            options={"ordering": ["recorded_at", "revision_id"]},
        ),
        migrations.CreateModel(
            name="CorrectiveActionRevision",
            fields=[
                ("revision_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("actor_kind", models.CharField(choices=ACTOR_KIND_CHOICES, default="individual", max_length=16)),
                ("actor_display_name", models.CharField(blank=True, max_length=255)),
                ("actor_organisation_id", models.UUIDField(blank=True, null=True)),
                ("occurred_at", models.DateTimeField(blank=True, null=True)),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("time_quality", models.CharField(choices=TIME_QUALITY_CHOICES, default="exact", max_length=16)),
                ("source_reference", models.TextField(blank=True)),
                ("project_id", models.UUIDField(db_index=True)),
                ("revision_label", models.CharField(max_length=80)),
                ("correction_reason", models.TextField(blank=True)),
                ("supersedes_revision_id", models.UUIDField(blank=True, null=True)),
                ("description", models.TextField()),
                ("responsible_party_name", models.CharField(blank=True, max_length=255)),
                ("responsible_organisation_id", models.UUIDField(blank=True, null=True)),
                ("due_at", models.DateTimeField(blank=True, null=True)),
                ("actor", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to=settings.AUTH_USER_MODEL)),
                ("action", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="revisions", to="history.correctiveaction")),
            ],
            options={"ordering": ["recorded_at", "revision_id"]},
        ),
        migrations.CreateModel(
            name="ObservationStatusEvent",
            fields=[
                ("event_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("actor_kind", models.CharField(choices=ACTOR_KIND_CHOICES, default="individual", max_length=16)),
                ("actor_display_name", models.CharField(blank=True, max_length=255)),
                ("actor_organisation_id", models.UUIDField(blank=True, null=True)),
                ("occurred_at", models.DateTimeField(blank=True, null=True)),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("time_quality", models.CharField(choices=TIME_QUALITY_CHOICES, default="exact", max_length=16)),
                ("source_reference", models.TextField(blank=True)),
                ("project_id", models.UUIDField(db_index=True)),
                ("reason", models.TextField(blank=True)),
                ("from_status", models.CharField(blank=True, choices=[("open", "Open"), ("under_review", "Under review"), ("confirmed", "Confirmed"), ("disputed", "Disputed"), ("closed", "Closed"), ("reopened", "Reopened"), ("withdrawn", "Withdrawn")], max_length=24)),
                ("to_status", models.CharField(choices=[("open", "Open"), ("under_review", "Under review"), ("confirmed", "Confirmed"), ("disputed", "Disputed"), ("closed", "Closed"), ("reopened", "Reopened"), ("withdrawn", "Withdrawn")], max_length=24)),
                ("actor", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to=settings.AUTH_USER_MODEL)),
                ("observation", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="status_events", to="history.observation")),
                ("observation_revision", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="status_events", to="history.observationrevision")),
            ],
            options={"ordering": ["occurred_at", "recorded_at", "event_id"]},
        ),
        migrations.CreateModel(
            name="CorrectiveActionStatusEvent",
            fields=[
                ("event_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("actor_kind", models.CharField(choices=ACTOR_KIND_CHOICES, default="individual", max_length=16)),
                ("actor_display_name", models.CharField(blank=True, max_length=255)),
                ("actor_organisation_id", models.UUIDField(blank=True, null=True)),
                ("occurred_at", models.DateTimeField(blank=True, null=True)),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("time_quality", models.CharField(choices=TIME_QUALITY_CHOICES, default="exact", max_length=16)),
                ("source_reference", models.TextField(blank=True)),
                ("project_id", models.UUIDField(db_index=True)),
                ("reason", models.TextField(blank=True)),
                ("from_status", models.CharField(blank=True, choices=[("proposed", "Proposed"), ("accepted", "Accepted"), ("in_progress", "In progress"), ("submitted_for_verification", "Submitted for verification"), ("verified", "Verified"), ("not_verified", "Not verified"), ("closed", "Closed"), ("cancelled", "Cancelled"), ("reopened", "Reopened")], max_length=32)),
                ("to_status", models.CharField(choices=[("proposed", "Proposed"), ("accepted", "Accepted"), ("in_progress", "In progress"), ("submitted_for_verification", "Submitted for verification"), ("verified", "Verified"), ("not_verified", "Not verified"), ("closed", "Closed"), ("cancelled", "Cancelled"), ("reopened", "Reopened")], max_length=32)),
                ("actor", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to=settings.AUTH_USER_MODEL)),
                ("action", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="status_events", to="history.correctiveaction")),
                ("action_revision", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="status_events", to="history.correctiveactionrevision")),
            ],
            options={"ordering": ["occurred_at", "recorded_at", "event_id"]},
        ),
        migrations.AddConstraint(
            model_name="observation",
            constraint=models.UniqueConstraint(fields=("project_id", "observation_code"), name="hist_obs_code_project_uniq"),
        ),
        migrations.AddConstraint(
            model_name="correctiveaction",
            constraint=models.UniqueConstraint(fields=("project_id", "action_code"), name="hist_action_code_project_uniq"),
        ),
        migrations.AddConstraint(
            model_name="observationrevision",
            constraint=models.UniqueConstraint(fields=("observation", "revision_label"), name="hist_obs_revision_label_uniq"),
        ),
        migrations.AddConstraint(
            model_name="correctiveactionrevision",
            constraint=models.UniqueConstraint(fields=("action", "revision_label"), name="hist_action_revision_label_uniq"),
        ),
        migrations.AddIndex(
            model_name="observationstatusevent",
            index=models.Index(fields=["project_id", "occurred_at"], name="hist_obs_event_occur_idx"),
        ),
        migrations.AddIndex(
            model_name="correctiveactionstatusevent",
            index=models.Index(fields=["project_id", "occurred_at"], name="hist_action_event_occur_idx"),
        ),
    ]
