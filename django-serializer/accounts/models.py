from django.db import models


class UserProfile(models.Model):
    username = models.CharField(max_length=30, unique=True)
    email = models.EmailField()
    age = models.PositiveSmallIntegerField(null=True, blank=True)
    bio = models.CharField(max_length=200, blank=True, default="")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.username
