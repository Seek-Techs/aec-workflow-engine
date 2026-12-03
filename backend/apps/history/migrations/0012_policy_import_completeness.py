# C5-IMPL-01.R2 — mark imported historical policy approval completeness.
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("history", "0011_policy_approval_origin"),
    ]

    operations = [
        migrations.AddField(
            model_name="identitypolicyreference",
            name="registration_import_complete",
            field=models.BooleanField(default=False),
        ),
    ]
