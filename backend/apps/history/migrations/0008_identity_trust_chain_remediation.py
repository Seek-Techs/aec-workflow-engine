# C5-IMPL-01.R — identity trust-chain remediation.
from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


def populate_event_sequences(apps, schema_editor):
    Event = apps.get_model("history", "IdentityBindingStatusEvent")
    db = schema_editor.connection.alias
    bindings = Event.objects.using(db).values_list("binding_id", flat=True).distinct()
    for binding_id in bindings:
        rows = Event.objects.using(db).filter(binding_id=binding_id).order_by("recorded_at", "event_id")
        for sequence, row in enumerate(rows.iterator(), start=1):
            Event.objects.using(db).filter(pk=row.pk).update(event_sequence=sequence)


class Migration(migrations.Migration):
    dependencies = [
        ("history", "0007_identity_foundation"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]
    operations = [
        migrations.AddField(
            model_name="identitypolicyreference", name="registration_status",
            field=models.CharField(choices=[("pending", "Pending"), ("approved", "Approved"), ("disputed", "Disputed"), ("withdrawn", "Withdrawn")], default="pending", max_length=16),
        ),
        migrations.AddField(model_name="identitypolicyreference", name="registration_authority_reference", field=models.TextField(blank=True)),
        migrations.AddField(model_name="identitypolicyreference", name="registration_approval_reference", field=models.TextField(blank=True)),
        migrations.AddField(model_name="identitypolicyreference", name="registration_evidence_references", field=models.JSONField(blank=True, default=list)),
        migrations.AddField(model_name="identitypolicyreference", name="registration_approved_at", field=models.DateTimeField(blank=True, null=True)),
        migrations.AddField(model_name="identitypolicyreference", name="policy_content_sha256", field=models.CharField(blank=True, max_length=64)),
        migrations.AddField(
            model_name="identitypolicyreference", name="registration_approved_by",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="approved_identity_policy_registrations", to=settings.AUTH_USER_MODEL),
        ),
        migrations.AddField(
            model_name="identitypolicyreference", name="registration_approved_by_identity",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="approved_identity_policy_registrations", to="history.individualidentity"),
        ),
        migrations.AddField(
            model_name="identitybindingstatusevent", name="event_sequence",
            field=models.PositiveIntegerField(default=0, editable=False),
        ),
        migrations.AddField(
            model_name="identitybindingstatusevent", name="actor_attribution_status",
            field=models.CharField(choices=[("verified_individual", "Verified individual"), ("account_only_unverified", "Account only; individual unverified"), ("unknown", "Unknown"), ("system", "System"), ("imported_source", "Imported source")], default="account_only_unverified", max_length=32),
        ),
        migrations.RunPython(populate_event_sequences, migrations.RunPython.noop),
        migrations.AddConstraint(
            model_name="identitybindingstatusevent",
            constraint=models.UniqueConstraint(fields=("binding", "event_sequence"), name="identity_binding_event_seq_uniq"),
        ),
        migrations.AlterModelOptions(
            name="identitybindingstatusevent",
            options={"ordering": ["binding_id", "event_sequence"]},
        ),
    ]
