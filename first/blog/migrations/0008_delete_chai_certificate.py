from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("blog", "0007_alter_chai_certificate_id_alter_chaireview_id_and_more"),
    ]

    operations = [
        migrations.DeleteModel(
            name="chai_certificate",
        ),
    ]
