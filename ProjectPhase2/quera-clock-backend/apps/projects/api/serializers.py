from rest_framework import serializers

from apps.clients.models import Client
from apps.projects.models import Project
from apps.workspaces.models import WorkspaceMembership


class AbsoluteImageField(serializers.ImageField):
    def to_representation(self, value):
        if not value:
            return None

        url = super().to_representation(value)

        request = self.context.get("request")

        if request:
            return request.build_absolute_uri(url)

        return url


class ProjectSerializer(serializers.ModelSerializer):
    client = serializers.SerializerMethodField()
    client_id = serializers.PrimaryKeyRelatedField(
        source="client",
        queryset=Client.objects.all(),
        allow_null=True,
        required=False,
        write_only=True,
    )
    thumbnail = AbsoluteImageField(required=False, allow_null=True)

    class Meta:
        model = Project
        fields = (
            "id",
            "workspace",
            "name",
            "color",
            "description",
            "thumbnail",
            "is_archived",
            "client",
            "client_id",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")
        validators = []

    def to_internal_value(self, data):
        if hasattr(data, 'copy'):
            data = data.copy()

        clear_thumbnail = data.get("clear_thumbnail")
        if clear_thumbnail in ("true", "True", True):
            data["thumbnail"] = None
        data.pop("clear_thumbnail", None)

        workspace_id = data.get("workspace_id")
        workspace = data.get("workspace")
        if workspace_id and not workspace:
            data["workspace"] = workspace_id

        client = data.get("client")
        client_id = data.get("client_id")
        if client and not client_id:
            if isinstance(client, dict) and "id" in client:
                data["client_id"] = client["id"]
            else:
                data["client_id"] = client
        if client_id == "":
            data["client_id"] = None

        return super().to_internal_value(data)

    def get_client(self, obj):
        if obj.client is None:
            return None

        client = obj.client
        id = client.id
        name = client.name
        thumbnail = client.thumbnail

        res = {
            "id": id,
            "name": name,
            "thumbnail": thumbnail
        }

        if self.context.get("request"):
            res["thumbnail"] = AbsoluteImageField().to_representation(thumbnail)

        return res

    def validate(self, attrs):
        if self.instance is None:
            # create mode
            workspace = attrs.get("workspace")
            name = attrs.get("name")
            client = attrs.get("client")

        else:
            # update mode
            workspace = attrs.get("workspace", self.instance.workspace)
            name = attrs.get("name", self.instance.name)
            client = attrs.get("client", self.instance.client)

        user = self.context.get('request').user
        membership = WorkspaceMembership.objects.filter(workspace=workspace, user=user).first()

        if membership and membership.is_active:
            name = name.strip()
            attrs["name"] = name

            projects = Project.objects.filter(workspace=workspace, name__iexact=name, is_deleted=False)
            if self.instance:
                projects = projects.exclude(pk=self.instance.pk)
            if projects.exists():
                raise serializers.ValidationError({"name": "A project with this name already exists in this workspace."})

            project_workspace = workspace

            if client is not None:
                client_workspace = client.workspace
                if project_workspace != client_workspace:
                    raise serializers.ValidationError({"client_id": "Selected client does not belong to this workspace."})
        else:
            raise serializers.ValidationError({"workspace": "You do not have access to this workspace."})

        return attrs
