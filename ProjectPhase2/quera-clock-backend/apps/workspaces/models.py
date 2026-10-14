from core.models.base import TimestampedModel, SoftDeleteQuerySet, SoftDeleteManager
from django.db import models
from apps.users.models import User
from django.db.models import Q
from django.conf import settings


class WorkspaceQuerySet(SoftDeleteQuerySet):
    def visible_to(self, user):
        if not user or not user.is_authenticated:
            return self.none()
        return self.active().filter(workspace__memberships__user=user, workspace__memberships__is_active=True,
                                    workspace__memberships__is_deleted=False)


# class WorkspaceManager(SoftDeleteManager.from_queryset(WorkspaceQuerySet)):
#     def get_queryset(self):
#         return super().get_queryset().visible_to()


class WorkspaceMembershipQuerySet(SoftDeleteQuerySet):
    def enabled(self):
        return self.active().filter(is_active=True)

    def for_user(self, user=None):
        qs = self.enabled()
        if user:
            return qs.filter(user=user)
        return qs


class WorkspaceMembershipManager(SoftDeleteManager.from_queryset(WorkspaceMembershipQuerySet)):
    def get_queryset(self):
        return super().get_queryset().for_user()


class Workspace(TimestampedModel):
    name = models.CharField(max_length=255)
    description = models.TextField(null=True, blank=True)
    thumbnail = models.ImageField(upload_to='workspaces/', null=True)
    owner = models.ForeignKey(to=settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="owned_workspaces")
    objects = SoftDeleteManager.from_queryset(WorkspaceQuerySet)()

    class Meta:
        ordering = ("name", "created_at")
        constraints = [
            models.UniqueConstraint(
                fields=("owner", "name"),
                condition=Q(is_deleted=False),
                name="unique_workspace_name_per_owner",
            ),
        ]

    def __str__(self):
        return self.name


class WorkspaceMembership(TimestampedModel):
    class Role(models.TextChoices):
        OWNER = "owner", "Owner"
        ADMIN = "admin", "Admin"
        MEMBER = "member", "Member"

    workspace = models.ForeignKey(to=Workspace, on_delete=models.CASCADE, related_name="memberships")
    user = models.ForeignKey(to=settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="workspace_memberships")
    role = models.CharField(max_length=6, choices=Role.choices, default=Role.MEMBER)
    is_active = models.BooleanField(default=True)
    joined_at = models.DateTimeField(auto_now_add=True)
    objects = WorkspaceMembershipManager()

    class Meta:
        ordering = ("workspace__name", "user__mobile")
        constraints = [
            models.UniqueConstraint(
                fields=("workspace", "user"),
                condition=Q(is_deleted=False),
                name="unique_workspace_membership",
            ),
        ]

    def __str__(self):
        return f"{self.user} @ {self.workspace}"
