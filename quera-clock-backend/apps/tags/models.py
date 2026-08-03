from core.models.base import TimestampedModel, SoftDeleteQuerySet, SoftDeleteManager
from django.db import models
from apps.workspaces.models import Workspace
from django.db.models import Q


class TagQuerySet(SoftDeleteQuerySet):
    def visible_to(self, user):
        if not user or not user.is_authenticated:
            return self.none()
        return self.active().filter(workspace__memberships__user=user, workspace__memberships__is_active=True,
                                    workspace__memberships__is_deleted=False)


class TagManager(SoftDeleteManager.from_queryset(TagQuerySet)):
    def get_queryset(self):
        return super().get_queryset().visible_to()


class Tag(TimestampedModel):
    workspace = models.ForeignKey(to=Workspace, on_delete=models.CASCADE, related_name="tags")
    name = models.CharField(max_length=120)
    color = models.CharField(max_length=20, default="#64748b")
    objects = TagManager()

    class Meta:
        ordering = ("name",)
        constraints = [
            models.UniqueConstraint(
                fields=("workspace", "name"),
                condition=Q(is_deleted=False),
                name="unique_tag_name_per_workspace",
            ),
        ]

    def __str__(self):
        return self.name
