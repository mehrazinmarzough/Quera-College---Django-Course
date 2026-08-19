from django.db import migrations


def move_info(apps, _):
    # TODO
        #  - Use apps.get_model('people', 'Person') to get the historical model.
        #  - Loop through all Person objects.
        #  - Extract values from:
                # person.fullname
                # person.information
        #  - Parse the strings and assign the extracted values to the new fields.
        #  - Save each person.
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('people', '0001_initial'),
    ]

    operations = [
        # TODO
            # 1. Add the new fields (first_name, last_name, id_code, born_in, birth_year)
            #    with null=True so the migration can run even if existing rows have no values yet.
            # 3. Add migrations.RunPython(move_info) to execute the data migration.
            # 4. Remove the old fields:
            #       - fullname
            #       - information
            # 5. Alter the new fields to remove null=True so they become required.
    ]
