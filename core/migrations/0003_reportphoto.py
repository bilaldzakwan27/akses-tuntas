import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('core', '0002_report_trash')]
    operations = [
        migrations.CreateModel(
            name='ReportPhoto',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('content', models.BinaryField(editable=False)),
                ('case', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='photo', to='core.case')),
            ],
        ),
    ]
