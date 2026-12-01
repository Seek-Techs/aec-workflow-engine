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
COMMENT_STATUS_CHOICES = [
    ("open", "Open"),
    ("response_received", "Response received"),
    ("under_review", "Under review"),
    ("accepted", "Accepted"),
    ("not_accepted", "Not accepted"),
    ("closed", "Closed"),
    ("reopened", "Reopened"),
    ("withdrawn", "Withdrawn"),
]


class Migration(migrations.Migration):
    dependencies = [
        ("history", "0002_observation_corrective_action_history"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="ContractorSubmission",
            fields=[
                ("submission_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("project_id", models.UUIDField(db_index=True)),
                ("submission_reference", models.CharField(max_length=100)),
                ("title", models.CharField(max_length=255)),
                ("work_package_reference", models.CharField(blank=True, max_length=255)),
                ("contractor_organisation_id", models.UUIDField(blank=True, null=True)),
                ("contractor_name_snapshot", models.CharField(blank=True, max_length=255)),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("created_by", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["submission_reference", "submission_id"]},
        ),
        migrations.CreateModel(
            name="SubmissionVersion",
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
                ("content", models.JSONField(blank=True, default=dict)),
                ("file_asset_id", models.UUIDField(blank=True, null=True)),
                ("contractor_organisation_id", models.UUIDField(blank=True, null=True)),
                ("contractor_name_snapshot", models.CharField(blank=True, max_length=255)),
                ("actor", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to=settings.AUTH_USER_MODEL)),
                ("submission", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="versions", to="history.contractorsubmission")),
            ],
            options={"ordering": ["recorded_at", "revision_id"]},
        ),
        migrations.CreateModel(
            name="ReviewComment",
            fields=[
                ("comment_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("project_id", models.UUIDField(db_index=True)),
                ("comment_reference", models.CharField(max_length=100)),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("created_by", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to=settings.AUTH_USER_MODEL)),
                ("submission_version", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="review_comments", to="history.submissionversion")),
            ],
            options={"ordering": ["comment_reference", "comment_id"]},
        ),
        migrations.CreateModel(
            name="ReviewCommentRevision",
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
                ("comment_text", models.TextField()),
                ("subject_reference", models.TextField()),
                ("severity", models.CharField(blank=True, max_length=32)),
                ("category", models.CharField(blank=True, max_length=64)),
                ("actor", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to=settings.AUTH_USER_MODEL)),
                ("comment", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="revisions", to="history.reviewcomment")),
            ],
            options={"ordering": ["recorded_at", "revision_id"]},
        ),
        migrations.CreateModel(
            name="ReviewCommentStatusEvent",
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
                ("from_status", models.CharField(blank=True, choices=COMMENT_STATUS_CHOICES, max_length=24)),
                ("to_status", models.CharField(choices=COMMENT_STATUS_CHOICES, max_length=24)),
                ("actor", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to=settings.AUTH_USER_MODEL)),
                ("comment", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="status_events", to="history.reviewcomment")),
                ("comment_revision", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="status_events", to="history.reviewcommentrevision")),
            ],
            options={"ordering": ["occurred_at", "recorded_at", "event_id"]},
        ),
        migrations.CreateModel(
            name="ContractorResponse",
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
                ("response_text", models.TextField()),
                ("contractor_organisation_id", models.UUIDField(blank=True, null=True)),
                ("contractor_name_snapshot", models.CharField(blank=True, max_length=255)),
                ("correction_reason", models.TextField(blank=True)),
                ("actor", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to=settings.AUTH_USER_MODEL)),
                ("comment", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="contractor_responses", to="history.reviewcomment")),
                ("submission_version", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="contractor_responses", to="history.submissionversion")),
                ("supersedes_response", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="superseding_responses", to="history.contractorresponse")),
            ],
            options={"ordering": ["occurred_at", "recorded_at", "event_id"]},
        ),
        migrations.AddConstraint(
            model_name="contractorsubmission",
            constraint=models.UniqueConstraint(fields=("project_id", "submission_reference"), name="hist_sub_ref_project_uniq"),
        ),
        migrations.AddConstraint(
            model_name="submissionversion",
            constraint=models.UniqueConstraint(fields=("submission", "revision_label"), name="hist_sub_version_label_uniq"),
        ),
        migrations.AddConstraint(
            model_name="reviewcomment",
            constraint=models.UniqueConstraint(fields=("project_id", "comment_reference"), name="hist_comment_ref_project_uniq"),
        ),
        migrations.AddConstraint(
            model_name="reviewcommentrevision",
            constraint=models.UniqueConstraint(fields=("comment", "revision_label"), name="hist_comment_revision_label_uniq"),
        ),
        migrations.AddIndex(
            model_name="reviewcommentstatusevent",
            index=models.Index(fields=["project_id", "occurred_at"], name="hist_comment_event_occur_idx"),
        ),
        migrations.AddIndex(
            model_name="contractorresponse",
            index=models.Index(fields=["project_id", "occurred_at"], name="hist_response_occur_idx"),
        ),
    ]
