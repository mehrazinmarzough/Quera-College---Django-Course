# Generated for the starter project.
from django.db import migrations, models

class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name='Report',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=180)),
                ('reporter', models.CharField(blank=True, max_length=120, null=True)),
                ('category', models.CharField(max_length=120)),
                ('body', models.TextField()),
                ('priority', models.IntegerField(blank=True, null=True)),
                ('is_public', models.BooleanField(default=False)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
            ],
            options={
                'ordering': ('-created_at',),
                'permissions': [
                    ('view_private_report', 'Can view private reports'),
                    ('edit_any_report', 'Can edit any report'),
                ],
            },
        ),
    ]
