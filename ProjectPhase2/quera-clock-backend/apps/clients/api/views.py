from rest_framework import viewsets
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated

from apps.clients.api.serializers import ClientSerializer
from apps.clients.models import Client
from apps.notifications.services import create_notification
from apps.workspaces.models import WorkspaceMembership


class ClientViewSet(viewsets.ModelViewSet):
    serializer_class = ClientSerializer
    permission_classes = [IsAuthenticated]
    parser_classes = [JSONParser, MultiPartParser, FormParser]

    def get_queryset(self):
        clients = Client.objects.visible_to(self.request.user)
        workspace = self.request.query_params.get("workspace")
        if workspace:
            clients = clients.filter(workspace__id=workspace)
        search = self.request.query_params.get("search")
        if search:
            clients = clients.filter(name__icontains=search)
        ordering = self.request.query_params.get("ordering")
        if ordering in ("name", "-name", "created_at", "-created_at"):
            clients = clients.order_by(ordering)

        return clients

    def _notify_workspace_members(self, workspace, title, body, event_type):
        memberships = WorkspaceMembership.objects.filter(workspace=workspace, is_active=True).select_related("user")
        for membership in memberships:
            create_notification(membership.user, title, body, event_type, meta={"workspace_name": workspace.name})

    def perform_create(self, serializer):
        serializer.save()
        workspace = serializer.instance.workspace
        self._notify_workspace_members(workspace,
                                       title="New client added",
                                       body=f"Client {serializer.instance.name} was added.",
                                       event_type="client_created")

    def perform_destroy(self, instance):
        workspace = instance.workspace
        client_name = instance.name
        instance.delete()
        self._notify_workspace_members(workspace, title="Client deleted", body=f"{client_name} got deleted", event_type="client_deleted")
