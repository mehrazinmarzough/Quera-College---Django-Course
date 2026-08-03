from core.models.base import TimestampedModel, SoftDeleteQuerySet, SoftDeleteManager
from django.db import models
from apps.workspaces.models import Workspace
from apps.clients.models import Client
from django.db.models import Q


class ProjectQuerySet(SoftDeleteQuerySet):
    def visible_to(self, user):
        if not user or not user.is_authenticated: return self.none()
        return self.active().filter(workspace__memberships__user=user, workspace__memberships__is_active=True,
                                    workspace__memberships__is_deleted=False)

    def not_archived(self):
        return super().filter(is_archived=False)


class ProjectManager(SoftDeleteManager.from_queryset(ProjectQuerySet)):
    def get_queryset(self):
        return super().get_queryset().visible_to()


class Project(TimestampedModel):
    workspace = models.ForeignKey(to=Workspace, on_delete=models.CASCADE, related_name="projects")
    client = models.ForeignKey(to=Client, null=True, on_delete=models.SET_NULL)
    name = models.CharField(max_length=255)
    color = models.CharField(max_length=20, default="#2563eb")
    description = models.TextField(null=True, blank=True)
    thumbnail = models.ImageField(blank=True, null=True, upload_to="projects/")
    is_archived = models.BooleanField(default=False)
    objects = ProjectManager()

    class Meta:
        ordering = ("name",)
        constraints = [
            models.UniqueConstraint(
                fields=("workspace", "name"),
                condition=Q(is_deleted=False),
                name="unique_project_name_per_workspace",
            ),
        ]

    def clean(self):
        if self.client and self.client.workspace != self.workspace:
            raise Exception("Client must belong to the same workspace.")

    def __str__(self):
        return self.name
