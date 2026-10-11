from rest_framework import serializers

from apps.clients.models import Client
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


class ClientSerializer(serializers.ModelSerializer):
    thumbnail = AbsoluteImageField(required=False, allow_null=True)

    class Meta:
        model = Client
        fields = "__all__"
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

        return super().to_internal_value(data)

    def validate(self, attrs):
        if self.instance is None:
            # create mode
            workspace = attrs.get("workspace")
            name = attrs.get("name")

        else:
            # update mode
            workspace = self.instance.workspace
            name = self.instance.name

        user = self.context.get('request').user
        membership = WorkspaceMembership.objects.filter(workspace=workspace, user=user).first()

        if membership and membership.is_active:
            name = name.strip()

            clients = Client.objects.filter(workspace=workspace, name__iexact=name)
            if self.instance:
                clients = clients.exclude(pk=self.instance.pk)
            if clients.exists():
                raise serializers.ValidationError({"name": "A client with this name already exists in this workspace."})
        else:
            raise serializers.ValidationError({"workspace": "You do not have access to this workspace."})

        return attrs
