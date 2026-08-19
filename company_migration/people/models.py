from django.db import models

# TODO:
    # Currently the person's data is stored in two fields: `fullname` and `information`.
    # Refactor the model so each piece of information is stored in its own field.
    #
    # Steps:
    # 1. Remove the fields `fullname` and `information`.
    # 2. Add the following fields to the model:
    #       - first_name (CharField, max_length=30)
    #       - last_name (CharField, max_length=50)
    #       - id_code (CharField, max_length=10)
    #       - born_in (CharField, max_length=30)
    #       - birth_year (PositiveSmallIntegerField)

class Person(models.Model):
    fullname = models.CharField(max_length=250, null=True)
    information = models.CharField(max_length=350, null=True)


