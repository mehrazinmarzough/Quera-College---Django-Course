import datetime
import uuid
from django.db import models
from django.utils.text import slugify


class Pet(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    species = models.CharField(max_length=100)
    is_vaccinated = models.BooleanField(default=False)

    def __str__(self):
        return self.name

    @property
    def vaccine_message(self):
        if self.is_vaccinated:
            return f"Great! {self.name} is vaccinated."

        return f"Oh no! {self.name} is not vaccinated yet."

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Visit(models.Model):
    pet = models.ForeignKey(to=Pet, on_delete=models.CASCADE)
    date = models.DateField(default=datetime.date.today())
    description = models.TextField()

    def __str__(self):
        return f"Visit for {self.pet.name} on {self.date}"
