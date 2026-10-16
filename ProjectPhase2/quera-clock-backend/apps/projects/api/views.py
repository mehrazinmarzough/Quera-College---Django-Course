from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.generics import get_object_or_404
from rest_framework.parsers import JSONParser, MultiPartParser, FormParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.notifications.services import create_notification
from apps.projects.api.serializers import ProjectSerializer
from apps.projects.models import Project
from apps.users.models import User


class ProjectViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectSerializer
    permission_classes = [IsAuthenticated]
    parser_classes = [JSONParser, MultiPartParser, FormParser]

    def get_queryset(self):
        user = self.request.user
        projects = Project.objects.visible_to(user)

        workspace_id = self.request.query_params.get("workspace")
        if workspace_id:
            projects = projects.filter(workspace__id=workspace_id)
        search = self.request.query_params.get("search")
        if search:
            projects = projects.filter(name__icontains=search)
        client_id = self.request.query_params.get("client")
        if client_id:
            projects = projects.filter(client__id=client_id)
        clients = self.request.query_params.get("clients")
        if clients:
            projects = projects.filter(client__in=clients)
        is_archived = self.request.query_params.get("is_archived")
        if is_archived in ("true", "false"):
            if is_archived == "true":
                is_archived = True
            else:
                is_archived = False
            projects = projects.filter(is_archived=is_archived)
        ordering = self.request.query_params.get("ordering")
        if ordering in ("name", "-name", "created_at", "-created_at"):
            projects = projects.order_by(ordering)

        return projects

    def _notify_workspace_members(self, workspace, title, body, event_type):
        users = User.objects.filter(workspace_memberships__workspace=workspace,
                                    is_active=True,
                                    workspace_memberships__is_active=True)
        for user in users:
            create_notification(user=user,
                                title=title,
                                body=body,
                                event_type=event_type,
                                meta={"workspace_name": workspace.name})

    def perform_create(self, serializer):
        project = serializer.save()
        self._notify_workspace_members(project.workspace, "New project created", f"project {project.name} created", "project_created")

    def perform_destroy(self, instance):
        workspace = instance.workspace
        name = instance.name
        instance.delete()
        self._notify_workspace_members(workspace, "Project deleted", f"project {name} deleted", "project_deleted")

    @action(detail=True, methods=["post"])
    def archive(self, request, pk=None):
        project = get_object_or_404(Project, pk=pk)
        project.is_archived = True
        project.save(update_fields=["is_archived"])
        return Response(data=self.get_serializer(project).data)

    @action(detail=True, methods=["post"])
    def unarchive(self, request, pk=None):
        project = get_object_or_404(Project, pk=pk)
        project.is_archived = False
        project.save(update_fields=["is_archived"])
        return Response(data=self.get_serializer(project).data)

    @action(detail=True, methods=["post"])
    def restore(self, request, pk=None):
        return self.unarchive(request, pk)

