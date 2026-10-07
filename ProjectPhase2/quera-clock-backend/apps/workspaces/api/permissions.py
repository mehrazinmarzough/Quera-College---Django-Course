from rest_framework.permissions import BasePermission

from apps.workspaces.models import Workspace, WorkspaceMembership

ROLE_RANK = {
    "owner": 3,
    "admin": 2,
    "manager": 2,
    "member": 1
}


def get_workspace_membership(user, workspace):
    if not user or not user.is_authenticated:
        return None
    return WorkspaceMembership.objects.filter(user=user, workspace=workspace, is_active=True, is_deleted=False).first()


def get_workspace_role(user, workspace):
    if workspace.owner_id == user.id:
        return "owner"
    membership = get_workspace_membership(user, workspace)
    if membership:
        return membership.role
    return None


def has_workspace_role(user, workspace, minimum_role):
    role = get_workspace_role(user, workspace)
    if not role:
        return False
    return ROLE_RANK[role] >= ROLE_RANK[minimum_role]


class CanManageWorkspace(BasePermission):
    def has_object_permission(self, request, view, obj):
        workspace = obj.workspace
        user = request.user
        return has_workspace_role(user, workspace, "admin")
