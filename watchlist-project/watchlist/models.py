from django.db import models


class WatchItem(models.Model):
    class TypeChoices(models.TextChoices):
        MOVIE = 'M', 'Movie'
        SERIES = 'S', 'Series'
    
    title = models.CharField(max_length=150)
    type = models.CharField(max_length=1, choices=TypeChoices.choices)
    poster = models.FileField(upload_to='posters/', null=True, blank=True, default='defaults/poster.jpg')
    url = models.URLField(null=True, blank=True)
    is_watched = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title}"
