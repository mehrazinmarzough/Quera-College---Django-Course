from django.db import models

from utils.base import SoftDeleteBaseModel


class Author(SoftDeleteBaseModel):
    username = models.CharField(max_length=150)
    email = models.EmailField()

    def __str__(self):
        return f"{self.username}"


class Profile(SoftDeleteBaseModel):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    bio = models.TextField()
    author = models.OneToOneField(to=Author, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class Category(SoftDeleteBaseModel):
    name = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.name}"


class Article(SoftDeleteBaseModel):
    title = models.CharField(max_length=200)
    content = models.TextField()
    author = models.ForeignKey(to=Author, on_delete=models.CASCADE, related_name='articles')
    category = models.ManyToManyField(to=Category, related_name='articles')

    def __str__(self):
        return f"{self.title}"
