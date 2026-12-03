# C5-IMPL-01.R — append-only identity-policy registration lifecycle.
import uuid

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("history", "0008_identity_trust_chain_remediation"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]
    operations = [
        migrations.CreateModel(
            name="IdentityPolicyRegistrationEvent",
            fields=[
                ("registration_event_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("event_sequence", models.PositiveIntegerField(default=0, editable=False)),
                ("from_status", models.CharField(blank=True, max_length=16)),
                ("to_status", models.CharField(choices=[("approved", "Approved"), ("disputed", "Disputed"), ("withdrawn", "Withdrawn")], max_length=16)),
                ("authority_reference", models.TextField(blank=True)),
                ("approval_reference", models.TextField(blank=True)),
                ("evidence_references", models.JSONField(blank=True, default=list)),
                ("reason", models.TextField()),
                ("occurred_at", models.DateTimeField(blank=True, null=True)),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("actor_account", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to=settings.AUTH_USER_MODEL)),
                ("actor_identity", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="history.individualidentity")),
                ("policy", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="registration_events", to="history.identitypolicyreference")),
            ],
            options={"ordering": ["policy_id", "event_sequence"]},
        ),
        migrations.AddConstraint(
            model_name="identitypolicyregistrationevent",
            constraint=models.UniqueConstraint(fields=("policy", "event_sequence"), name="identity_policy_event_seq_uniq"),
        ),
    ]
