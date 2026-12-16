from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("history", "0017_c503_wp03_typed_scope_assertions_mapping"),
    ]

    operations = [
        migrations.AlterField(
            model_name="unresolvedscopeassertion",
            name="source_json_pointer",
            field=models.TextField(blank=True),
        ),
        migrations.AlterField(
            model_name="approvalauthorityscopesourcemapping",
            name="source_json_pointer",
            field=models.TextField(blank=True),
        ),
    ]
