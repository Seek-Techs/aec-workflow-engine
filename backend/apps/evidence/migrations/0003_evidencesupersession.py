# Immutable EvidenceAsset replacement/supersession events.
import uuid
from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("evidence", "0002_evidencelink"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="EvidenceSupersession",
            fields=[
                ("evidence_supersession_id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("reason", models.TextField()),
                ("occurred_at", models.DateTimeField()),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("original_asset", models.OneToOneField(on_delete=django.db.models.deletion.PROTECT, related_name="supersession_event", to="evidence.evidenceasset")),
                ("replacement_asset", models.OneToOneField(on_delete=django.db.models.deletion.PROTECT, related_name="replacement_event", to="evidence.evidenceasset")),
                ("superseded_by", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="evidence_supersessions", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["recorded_at", "evidence_supersession_id"]},
        ),
    ]
