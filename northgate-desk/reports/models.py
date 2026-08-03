from django.db import models
from django.urls import reverse


class Report(models.Model):
    title = models.CharField(max_length=180)
    reporter = models.CharField(max_length=120, null=True, blank=True)
    category = models.CharField(max_length=120)
    body = models.TextField()
    priority = models.IntegerField(null=True, blank=True)
    is_public = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ('-created_at',)
        permissions = [
            ('view_private_report', 'Can view private reports'),
            ('edit_any_report', 'Can edit any report'),
        ]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('reports:report-detail', kwargs={'pk': self.pk})
