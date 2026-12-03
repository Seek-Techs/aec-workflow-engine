# C5-IMPL-01 — stable identity and controlled account-binding foundation.
import uuid

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("history", "0006_verification_attempt_evidence"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="IndividualIdentity",
            fields=[
                ("individual_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("display_label", models.CharField(max_length=255)),
                ("identity_source_reference", models.TextField()),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("created_by", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="created_individual_identities", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["recorded_at", "individual_id"]},
        ),
        migrations.CreateModel(
            name="IdentityPolicyReference",
            fields=[
                ("policy_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("project_id", models.UUIDField(db_index=True)),
                ("policy_code", models.CharField(max_length=100)),
                ("revision_label", models.CharField(max_length=80)),
                ("policy_content", models.JSONField()),
                ("source_reference", models.TextField()),
                ("effective_from", models.DateTimeField(blank=True, null=True)),
                ("effective_until", models.DateTimeField(blank=True, null=True)),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("created_by", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="created_identity_policy_references", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["recorded_at", "policy_id"]},
        ),
        migrations.CreateModel(
            name="IndividualAccountBinding",
            fields=[
                ("binding_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("project_id", models.UUIDField(db_index=True)),
                ("account_provider", models.CharField(max_length=80)),
                ("account_subject", models.CharField(max_length=255)),
                ("source_reference", models.TextField()),
                ("evidence_references", models.JSONField(blank=True, default=list)),
                ("occurred_at", models.DateTimeField(blank=True, null=True)),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("effective_from", models.DateTimeField(blank=True, null=True)),
                ("effective_until", models.DateTimeField(blank=True, null=True)),
                ("time_quality", models.CharField(choices=[("exact", "Exact"), ("approximate", "Approximate"), ("date_only", "Date only"), ("unknown", "Unknown")], default="exact", max_length=16)),
                ("account_user", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="individual_account_bindings", to=settings.AUTH_USER_MODEL)),
                ("established_by", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="established_account_bindings", to=settings.AUTH_USER_MODEL)),
                ("individual", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="account_bindings", to="history.individualidentity")),
            ],
            options={"ordering": ["recorded_at", "binding_id"]},
        ),
        migrations.CreateModel(
            name="IdentityBindingStatusEvent",
            fields=[
                ("event_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("project_id", models.UUIDField(db_index=True)),
                ("from_status", models.CharField(blank=True, choices=[("pending", "Pending"), ("verified", "Verified"), ("disputed", "Disputed"), ("revoked", "Revoked")], max_length=16, null=True)),
                ("to_status", models.CharField(choices=[("pending", "Pending"), ("verified", "Verified"), ("disputed", "Disputed"), ("revoked", "Revoked")], max_length=16)),
                ("actor_kind", models.CharField(choices=[("individual", "Individual"), ("system", "System process"), ("imported", "Imported source")], default="individual", max_length=16)),
                ("actor_display_name", models.CharField(max_length=255)),
                ("reason", models.TextField()),
                ("evidence_references", models.JSONField(blank=True, default=list)),
                ("occurred_at", models.DateTimeField(blank=True, null=True)),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("effective_at", models.DateTimeField(blank=True, null=True)),
                ("time_quality", models.CharField(choices=[("exact", "Exact"), ("approximate", "Approximate"), ("date_only", "Date only"), ("unknown", "Unknown")], default="exact", max_length=16)),
                ("actor_account", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to=settings.AUTH_USER_MODEL)),
                ("actor_identity", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.individualidentity")),
                ("binding", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="status_events", to="history.individualaccountbinding")),
                ("identity_policy", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="binding_status_events", to="history.identitypolicyreference")),
            ],
            options={"ordering": ["recorded_at", "event_id"]},
        ),
        migrations.AddConstraint(
            model_name="identitypolicyreference",
            constraint=models.UniqueConstraint(fields=("project_id", "policy_code", "revision_label"), name="identity_policy_project_revision_uniq"),
        ),
        migrations.AddIndex(
            model_name="individualaccountbinding",
            index=models.Index(fields=["project_id", "account_provider", "account_subject"], name="idbind_project_subject_idx"),
        ),
        migrations.AddIndex(
            model_name="identitybindingstatusevent",
            index=models.Index(fields=["project_id", "occurred_at"], name="idbind_event_project_occur_idx"),
        ),
    ]
