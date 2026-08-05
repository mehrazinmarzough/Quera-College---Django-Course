from __future__ import annotations

from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from . import services, utils

class BlogPost(models.Model):
    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"

    STATUS_CHOICES = [
        (DRAFT, "Draft"),
        (PUBLISHED, "Published"),
        (ARCHIVED, "Archived"),
    ]

    title = models.CharField(max_length=220)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    body = models.TextField(blank=True)
    views = models.PositiveIntegerField(default=0)
    likes = models.PositiveIntegerField(default=0)
    comments_count = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default=DRAFT)
    published_at = models.DateTimeField(null=True, blank=True)

    def __str__(self) -> str:
        return utils.normalize_title(self.title)

    def clean(self):
        super().clean()
        if self.status == self.PUBLISHED and not self.body.strip():
            raise ValidationError({"body": "Published posts need content."})
        if len(self.title.strip()) < 3:
            raise ValidationError({"title": "Title is too short."})

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = utils.build_slug(self.title)
        if self.status == self.PUBLISHED and self.published_at is None:
            self.published_at = timezone.now()
        super().save(*args, **kwargs)

    def short_title(self) -> str:
        return utils.normalize_title(self.title)

    def slug_value(self) -> str:
        return utils.build_slug(self.title)

    def reading_time(self) -> int:
        return services.calculate_reading_time(self.body)

    def engagement_tier(self) -> str:
        return services.engagement_tier(self.views, self.likes, self.comments_count)

    def can_archive(self) -> bool:
        return services.can_archive(self.status, self.views)

    def publish(self) -> bool:
        if self.status == self.PUBLISHED:
            return False
        self.status = self.PUBLISHED
        self.full_clean()
        self.save()
        return True

    def archive(self) -> bool:
        if not self.can_archive():
            return False
        self.status = self.ARCHIVED
        self.save(update_fields=["status"])
        return True
