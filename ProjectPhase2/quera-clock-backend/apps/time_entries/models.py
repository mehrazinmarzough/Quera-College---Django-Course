import datetime

from django.conf import settings
from django.utils import timezone

from core.models.base import TimestampedModel, SoftDeleteQuerySet, SoftDeleteManager
from django.db import models
from apps.workspaces.models import Workspace
from apps.users.models import User
from apps.projects.models import Project
from apps.tags.models import Tag
from django.db.models import Q


class TimeEntryQuerySet(SoftDeleteQuerySet):
    def visible_to(self, user):
        if not user or not user.is_authenticated:
            return self.none()
        return self.filter(user=user)

    def running(self):
        return self.filter(end_time__isnull=True)


# class TimeEntryManager(SoftDeleteManager.from_queryset(TimeEntryQuerySet)):
#     def get_queryset(self):
#         return super().get_queryset().visible_to()


class TimeEntry(TimestampedModel):
    workspace = models.ForeignKey(to=Workspace, on_delete=models.CASCADE, related_name="time_entries")
    user = models.ForeignKey(to=settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="time_entries")
    project = models.ForeignKey(to=Project, blank=True, null=True, on_delete=models.SET_NULL, related_name="time_entries")
    tags = models.ManyToManyField(to=Tag, blank=True, related_name="time_entries")
    description = models.TextField(null=True, blank=True)
    start_time = models.DateTimeField(default=timezone.now)
    end_time = models.DateTimeField(null=True, blank=True)
    duration = models.DurationField(null=True, blank=True)
    is_billable = models.BooleanField(default=False)

    class Meta:
        verbose_name_plural = "time entries"

        ordering = ("-start_time", "-created_at")
        constraints = [
            models.UniqueConstraint(
                fields=("workspace", "user"),
                condition=Q(end_time__isnull=True, is_deleted=False),
                name="unique_running_entry_per_user_workspace",
            ),
        ]

    @property
    def duration_seconds(self):
        if not self.duration or self.duration == "":
            return None

        return self.duration.total_seconds()

    def clean(self):
        if self.project:
            if not self.workspace.projects.contains(self.project):
                raise Exception("Project must belong to the same workspace.")

        if self.end_time < self.start_time:
            raise Exception("End time must be after start time.")

    def save(self, **kwargs):
        if self.end_time:
            self.duration = max(self.end_time - self.start_time, datetime.timedelta())
        else:
            self.duration = None

        super().save(**kwargs)

    def stop(self, ended_at=None):
        self.end_time = ended_at or timezone.now()
        self.full_clean()
        self.save()
        return self

    def __str__(self):
        return f"{self.user.name} {self.start_time}"
