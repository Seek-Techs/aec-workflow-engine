# C5-IMPL-01.R — one-time, externally evidenced project trust-root bootstrap.
import uuid

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("history", "0009_identity_policy_registration_lifecycle"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="IdentityTrustBootstrap",
            fields=[
                ("bootstrap_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("project_id", models.UUIDField(db_index=True)),
                ("account_provider", models.CharField(max_length=80)),
                ("account_subject", models.CharField(max_length=255)),
                ("bootstrap_actor_provider", models.CharField(max_length=80)),
                ("bootstrap_actor_subject", models.CharField(max_length=255)),
                ("authority_basis_reference", models.TextField()),
                ("bootstrap_provenance_reference", models.TextField()),
                ("evidence_basis", models.JSONField()),
                ("occurred_at", models.DateTimeField()),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("effective_from", models.DateTimeField(blank=True, null=True)),
                ("effective_until", models.DateTimeField(blank=True, null=True)),
                ("binding", models.OneToOneField(on_delete=django.db.models.deletion.PROTECT, related_name="trust_bootstrap_record", to="history.individualaccountbinding")),
                ("bootstrap_actor_account", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="performed_identity_trust_bootstraps", to=settings.AUTH_USER_MODEL)),
                ("bootstrap_actor_identity", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="performed_identity_trust_bootstraps", to="history.individualidentity")),
                ("bootstrap_identity", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="trust_bootstrap_records", to="history.individualidentity")),
            ],
            options={"ordering": ["recorded_at", "bootstrap_id"]},
        ),
        migrations.AddConstraint(
            model_name="identitytrustbootstrap",
            constraint=models.UniqueConstraint(fields=("project_id",), name="identity_trust_bootstrap_project_uniq"),
        ),
        migrations.AddField(
            model_name="identitybindingstatusevent",
            name="trust_bootstrap",
            field=models.OneToOneField(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="verification_event", to="history.identitytrustbootstrap"),
        ),
    ]
