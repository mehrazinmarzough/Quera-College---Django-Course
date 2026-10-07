from rest_framework import serializers

from apps.users.api.serializers import UserSerializer
from apps.users.models import User
from apps.workspaces.models import Workspace, WorkspaceMembership
from apps.workspaces.api.permissions import get_workspace_role


class AbsoluteImageField(serializers.ImageField):
    def to_representation(self, value):
        if not value:
            return None

        url = super().to_representation(value)

        request = self.context.get("request")

        if request:
            return request.build_absolute_uri(url)

        return url


class WorkspaceSerializer(serializers.ModelSerializer):
    my_role = serializers.SerializerMethodField()
    thumbnail = AbsoluteImageField(required=False, allow_null=True)

    class Meta:
        model = Workspace
        fields = ["id", "name", "owner", "thumbnail", "description", "my_role"]
        read_only_fields = ["id", "owner", "my_role"]

    def get_my_role(self, obj):
        request = self.context.get("request")
        owner = request.user if request else None
        return get_workspace_role(owner, obj)

    def validate_name(self, value):
        name = value.strip()
        request = self.context.get("request")
        owner = request.user if request else None
        workspace = Workspace.objects.filter(owner=owner, name=name, is_deleted=False).first()
        if workspace:
            raise serializers.ValidationError(f"A workspace with the name {name} already exists")

        return name


class WorkspaceMembershipSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    user_id = serializers.PrimaryKeyRelatedField(source="user", queryset=User.objects.all(), write_only=True)

    class Meta:
        model = WorkspaceMembership
        fields = ["workspace", "user", "role", "is_active", "joined_at", "user_id"]

    def to_internal_value(self, data):
        user = data.get("user")
        if user:
            user_id = user
            data["user_id"] = user_id
        return super().to_internal_value(data)

    def validate(self, attrs):
        user = attrs.get("user")
        workspace = attrs.get("workspace")
        if user and workspace:
            membership = WorkspaceMembership.objects.filter(user=user, workspace__name=workspace.name, is_deleted=False)
            if membership.exists():
                raise serializers.ValidationError("This user is already a member of this workspace.")

        return attrs
