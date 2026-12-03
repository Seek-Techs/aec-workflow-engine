# C5-IMPL-01.R2 — explicitly distinguish imported historical policy approvals.
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("history", "0010_identity_trust_bootstrap"),
    ]

    operations = [
        migrations.AddField(
            model_name="identitypolicyreference",
            name="registration_origin",
            field=models.CharField(
                choices=[
                    ("controlled_event", "Controlled application event"),
                    ("imported_historical", "Imported historical approval"),
                ],
                default="controlled_event",
                max_length=32,
            ),
        ),
        migrations.AddField(
            model_name="identitypolicyreference",
            name="registration_import_provenance",
            field=models.TextField(blank=True),
        ),
    ]
