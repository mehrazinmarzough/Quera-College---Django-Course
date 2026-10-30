from rest_framework import viewsets
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated

from apps.notifications.services import create_notification
from apps.tags.api.serializers import TagSerializer
from apps.tags.models import Tag
from apps.users.models import User
from apps.workspaces.models import Workspace


class TagViewSet(viewsets.ModelViewSet):
    serializer_class = TagSerializer
    permission_classes = [IsAuthenticated]
    parser_classes = [JSONParser, MultiPartParser, FormParser]

    def get_queryset(self):
        tags = Tag.objects.visible_to(self.request.user)

        workspace_id = self.request.query_params.get("workspace")
        if workspace_id:
            tags = tags.filter(workspace=workspace_id)

        name = self.request.query_params.get("search")
        if name:
            tags = tags.filter(name__icontains=name)

        ordering = self.request.query_params.get("ordering")
        if ordering in ("name", "created_at", "-name", "-created_at"):
            tags = tags.order_by(ordering)

        return tags

    def _notify_workspace_members(self, workspace, title, body, event_type):
        users = User.objects.filter(workspace_memberships__workspace=workspace,
                                    is_active=True,
                                    workspace_memberships__is_active=True).distinct()
        for user in users:
            create_notification(user=user,
                                title=title,
                                body=body,
                                event_type=event_type,
                                meta={"workspace_name": workspace.name})

    def perform_create(self, serializer):
        tag = serializer.save()
        self._notify_workspace_members(tag.workspace, "New tag added", f"tag {tag.name} created", "tag_created")

    def perform_destroy(self, instance):
        workspace = instance.workspace
        tag_name = instance.name
        instance.is_deleted = True
        instance.save()
        self._notify_workspace_members(workspace, "Tag deleted", f"tag {tag_name} deleted", "tag_deleted")
