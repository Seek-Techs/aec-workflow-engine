import uuid
from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("evidence", "0003_evidencesupersession"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="EvidenceLinkWithdrawal",
            fields=[
                ("withdrawal_event_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("reason", models.TextField()),
                ("occurred_at", models.DateTimeField()),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("evidence_link", models.OneToOneField(on_delete=django.db.models.deletion.PROTECT, related_name="withdrawal_event", to="evidence.evidencelink")),
                ("withdrawn_by", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="evidence_link_withdrawal_events", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["occurred_at", "recorded_at", "withdrawal_event_id"]},
        ),
    ]
