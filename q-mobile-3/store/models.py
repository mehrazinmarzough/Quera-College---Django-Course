from django.db import models


class Brand(models.Model):
    name = models.CharField(max_length=32)
    nationality = models.CharField(max_length=32)

    def __str__(self):
        return self.name


class Mobile(models.Model):
    brand = models.ForeignKey(Brand, on_delete=models.CASCADE)
    model = models.CharField(max_length=32, unique=True)
    color = models.CharField(max_length=16)
    price = models.PositiveIntegerField()
    display_size = models.SmallIntegerField(default=5)
    is_available = models.BooleanField(default=True)
    made_in = models.CharField(max_length=32)

    def __str__(self):
        return f'{self.brand.name} {self.model}'
