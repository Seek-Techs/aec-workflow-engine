# C5-IMPL-02 — project membership and role-occupancy history.
import uuid

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("history", "0012_policy_import_completeness"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="ProjectMembership",
            fields=[
                ("membership_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("project_id", models.UUIDField(db_index=True)),
                ("organisation_id", models.UUIDField(blank=True, db_index=True, null=True)),
                ("membership_reference", models.CharField(blank=True, max_length=120)),
                ("source_reference", models.TextField()),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("created_by", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="created_project_memberships", to=settings.AUTH_USER_MODEL)),
                ("individual", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="project_memberships", to="history.individualidentity")),
            ],
            options={"ordering": ["recorded_at", "membership_id"]},
        ),
        migrations.AddIndex(
            model_name="projectmembership",
            index=models.Index(fields=["project_id", "individual"], name="hist_member_project_ind_idx"),
        ),
        migrations.CreateModel(
            name="RoleOccupancy",
            fields=[
                ("role_occupancy_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("project_id", models.UUIDField(db_index=True)),
                ("organisation_id", models.UUIDField(blank=True, db_index=True, null=True)),
                ("role_code", models.CharField(max_length=100)),
                ("role_label", models.CharField(max_length=255)),
                ("source_reference", models.TextField()),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("created_by", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="created_role_occupancies", to=settings.AUTH_USER_MODEL)),
                ("individual", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="role_occupancies", to="history.individualidentity")),
                ("membership", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="role_occupancies", to="history.projectmembership")),
            ],
            options={"ordering": ["recorded_at", "role_occupancy_id"]},
        ),
        migrations.AddIndex(
            model_name="roleoccupancy",
            index=models.Index(fields=["project_id", "individual"], name="hist_role_project_ind_idx"),
        ),
        migrations.AddIndex(
            model_name="roleoccupancy",
            index=models.Index(fields=["project_id", "role_code"], name="hist_role_project_code_idx"),
        ),
        migrations.CreateModel(
            name="ProjectMembershipEvent",
            fields=[
                ("event_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("project_id", models.UUIDField(db_index=True)),
                ("reason", models.TextField(blank=True)),
                ("actor_kind", models.CharField(choices=[("individual", "Individual"), ("system", "System process"), ("imported", "Imported source")], default="individual", max_length=16)),
                ("actor_display_name", models.CharField(blank=True, max_length=255)),
                ("actor_organisation_id", models.UUIDField(blank=True, null=True)),
                ("occurred_at", models.DateTimeField(blank=True, null=True)),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("time_quality", models.CharField(choices=[("exact", "Exact"), ("approximate", "Approximate"), ("date_only", "Date only"), ("unknown", "Unknown")], default="exact", max_length=16)),
                ("source_reference", models.TextField(blank=True)),
                ("event_sequence", models.PositiveIntegerField(editable=False)),
                ("event_type", models.CharField(choices=[("commenced", "Membership commenced"), ("appointed", "Role appointed"), ("suspended", "Suspended"), ("reinstated", "Reinstated"), ("ended", "Ended"), ("superseded", "Superseded")], max_length=16)),
                ("from_status", models.CharField(blank=True, choices=[("active", "Active"), ("suspended", "Suspended"), ("ended", "Ended"), ("superseded", "Superseded")], max_length=16)),
                ("to_status", models.CharField(choices=[("active", "Active"), ("suspended", "Suspended"), ("ended", "Ended"), ("superseded", "Superseded")], max_length=16)),
                ("effective_at", models.DateTimeField(blank=True, null=True)),
                ("event_data", models.JSONField(blank=True, default=dict)),
                ("source_time_context", models.JSONField(blank=True, default=dict)),
                ("actor", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to=settings.AUTH_USER_MODEL)),
                ("membership", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="lifecycle_events", to="history.projectmembership")),
            ],
            options={"ordering": ["occurred_at", "recorded_at", "event_id"]},
        ),
        migrations.AddConstraint(
            model_name="projectmembershipevent",
            constraint=models.UniqueConstraint(fields=("membership", "event_sequence"), name="hist_member_event_seq_uniq"),
        ),
        migrations.AddIndex(
            model_name="projectmembershipevent",
            index=models.Index(fields=["project_id", "occurred_at"], name="hist_member_event_occur_idx"),
        ),
        migrations.AddIndex(
            model_name="projectmembershipevent",
            index=models.Index(fields=["membership", "event_sequence"], name="hist_member_event_order_idx"),
        ),
        migrations.CreateModel(
            name="RoleOccupancyEvent",
            fields=[
                ("event_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("project_id", models.UUIDField(db_index=True)),
                ("reason", models.TextField(blank=True)),
                ("actor_kind", models.CharField(choices=[("individual", "Individual"), ("system", "System process"), ("imported", "Imported source")], default="individual", max_length=16)),
                ("actor_display_name", models.CharField(blank=True, max_length=255)),
                ("actor_organisation_id", models.UUIDField(blank=True, null=True)),
                ("occurred_at", models.DateTimeField(blank=True, null=True)),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("time_quality", models.CharField(choices=[("exact", "Exact"), ("approximate", "Approximate"), ("date_only", "Date only"), ("unknown", "Unknown")], default="exact", max_length=16)),
                ("source_reference", models.TextField(blank=True)),
                ("event_sequence", models.PositiveIntegerField(editable=False)),
                ("event_type", models.CharField(choices=[("commenced", "Membership commenced"), ("appointed", "Role appointed"), ("suspended", "Suspended"), ("reinstated", "Reinstated"), ("ended", "Ended"), ("superseded", "Superseded")], max_length=16)),
                ("from_status", models.CharField(blank=True, choices=[("active", "Active"), ("suspended", "Suspended"), ("ended", "Ended"), ("superseded", "Superseded")], max_length=16)),
                ("to_status", models.CharField(choices=[("active", "Active"), ("suspended", "Suspended"), ("ended", "Ended"), ("superseded", "Superseded")], max_length=16)),
                ("effective_at", models.DateTimeField(blank=True, null=True)),
                ("event_data", models.JSONField(blank=True, default=dict)),
                ("source_time_context", models.JSONField(blank=True, default=dict)),
                ("actor", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to=settings.AUTH_USER_MODEL)),
                ("role_occupancy", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="lifecycle_events", to="history.roleoccupancy")),
            ],
            options={"ordering": ["occurred_at", "recorded_at", "event_id"]},
        ),
        migrations.AddConstraint(
            model_name="roleoccupancyevent",
            constraint=models.UniqueConstraint(fields=("role_occupancy", "event_sequence"), name="hist_role_event_seq_uniq"),
        ),
        migrations.AddIndex(
            model_name="roleoccupancyevent",
            index=models.Index(fields=["project_id", "occurred_at"], name="hist_role_event_occur_idx"),
        ),
        migrations.AddIndex(
            model_name="roleoccupancyevent",
            index=models.Index(fields=["role_occupancy", "event_sequence"], name="hist_role_event_order_idx"),
        ),
    ]
