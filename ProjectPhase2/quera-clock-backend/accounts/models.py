from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female')
    ]

    address = models.TextField(blank=True, null=False)
    age = models.PositiveSmallIntegerField(blank=True, null=True)
    description = models.TextField(blank=True, null=False)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, blank=True, null=False, default='')
    phone = models.CharField(max_length=15, blank=True, null=False)