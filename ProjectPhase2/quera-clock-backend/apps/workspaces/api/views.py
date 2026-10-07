from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.parsers import JSONParser, MultiPartParser, FormParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.notifications.services import create_notification
from apps.workspaces.api.serializers import WorkspaceSerializer, WorkspaceMembershipSerializer
from apps.workspaces.models import WorkspaceMembership, Workspace
from apps.workspaces.api.permissions import CanManageWorkspace, has_workspace_role


class WorkspaceViewSet(viewsets.ModelViewSet):
    serializer_class = WorkspaceSerializer
    permission_classes = [IsAuthenticated]
    parser_classes = [JSONParser, MultiPartParser, FormParser]

    def get_queryset(self):
        user = self.request.user
        workspaces = Workspace.objects.filter(
            memberships__user=user,
            memberships__is_deleted=False,
        )
        search = self.request.query_params.get("search")
        ordering = self.request.query_params.get("ordering")
        if search:
            workspaces = workspaces.filter(name__icontains=search)
        if ordering and ordering in ("name", "created_at", "updated_at", "-name", "-created_at", "-updated_at"):
            workspaces = workspaces.order_by(ordering)
        return workspaces

    def perform_create(self, serializer):
        owner = self.request.user
        serializer.save(owner=owner)

    @action(detail=True, methods=["get"])
    def my_role(self, request, pk=None):
        user = request.user
        my_role = WorkspaceMembership.objects.filter(workspace__id=pk, user=user).first().role
        return Response({"role": my_role}, status=status.HTTP_200_OK)


class WorkspaceMembershipViewSet(viewsets.ModelViewSet):
    serializer_class = WorkspaceMembershipSerializer
    permission_classes = [IsAuthenticated, CanManageWorkspace]
    parser_classes = [JSONParser, MultiPartParser, FormParser]

    def get_queryset(self):
        user = self.request.user
        visible_workspaces = Workspace.objects.filter(memberships__user=user, memberships__is_deleted=False)
        memberships = WorkspaceMembership.objects.filter(workspace__in=visible_workspaces, is_deleted=False)

        workspace_id = self.request.query_params.get("workspace")
        if workspace_id:
            memberships = memberships.filter(workspace_id=workspace_id)
        return memberships

    def perform_create(self, serializer):
        workspace = serializer.validated_data.get("workspace")
        if not has_workspace_role(self.request.user, workspace, "admin"):
            raise PermissionDenied("You do not have permission to manage this workspace.")

        added_user = serializer.validated_data["user"]
        serializer.save()
        create_notification(user=added_user,
                            title="Membership Created",
                            body="you got added to the workspace",
                            event_type="workspace_membership_added",
                            meta={"workspace_name": workspace.name})

    def perform_update(self, serializer):
        membership = serializer.instance
        role = serializer.validated_data.get("role")
        membership.role = role
        membership.save(update_fields=["role"])
        create_notification(user=membership.user,
                            title="Membership Role Changed",
                            body="your role got changed in the workspace",
                            event_type="workspace_membership_role_changed",
                            meta={"workspace_name": membership.workspace.name,
                                  "new_role": role})

    def perform_destroy(self, instance):
        user = instance.user
        instance.delete()
        create_notification(user=user,
                            title="Membership Removed",
                            body="you got removed from the workspace",
                            event_type="workspace_membership_removed")

