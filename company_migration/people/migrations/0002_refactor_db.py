from django.db import migrations, models
import re


def move_info(apps, schema_editor):
    Person = apps.get_model("people", "Person")
    previous_people = Person.objects.all()

    for person in previous_people:
        full_name = re.split(':|;', person.fullname)
        first_name = full_name[1]
        last_name = full_name[3]
        person.first_name = first_name
        person.last_name = last_name

        information = re.split(':|;', person.information)
        for i in range(len(information)):
            if information[i] == "id_code":
                id_code = information[i + 1]
                person.id_code = id_code
            elif information[i] == "born_in":
                born_in = information[i + 1]
                person.born_in = born_in
            elif information[i] == "birth_year":
                birth_year = information[i + 1]
                person.birth_year = int(birth_year)

        person.save()


class Migration(migrations.Migration):

    dependencies = [
        ('people', '0001_initial'),
    ]

    operations = [
        migrations.AddField('Person', 'first_name', models.CharField(max_length=30, null=True)),
        migrations.AddField('Person', 'last_name', models.CharField(max_length=50, null=True)),
        migrations.AddField('Person', 'id_code', models.CharField(max_length=10, null=True)),
        migrations.AddField('Person', 'born_in', models.CharField(max_length=30, null=True)),
        migrations.AddField('Person', 'birth_year', models.PositiveSmallIntegerField(null=True)),
        migrations.RunPython(move_info),
        migrations.RemoveField('Person','fullname'),
        migrations.RemoveField('Person', 'information'),
        migrations.AlterField('Person', 'first_name', models.CharField(max_length=30)),
        migrations.AlterField('Person', 'last_name', models.CharField(max_length=50)),
        migrations.AlterField('Person', 'id_code', models.CharField(max_length=10)),
        migrations.AlterField('Person', 'born_in', models.CharField(max_length=30)),
        migrations.AlterField('Person', 'birth_year', models.PositiveSmallIntegerField())
    ]

