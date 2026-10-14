from rest_framework import serializers

from apps.tags.models import Tag
from apps.workspaces.models import WorkspaceMembership


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = "__all__"
        validators = []

    def to_internal_value(self, data):
        if hasattr(data, 'copy'):
            data = data.copy()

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
            attrs["name"] = name

            tags = Tag.objects.filter(workspace=workspace, name__iexact=name, is_deleted=False)
            if self.instance:
                tags = tags.exclude(pk=self.instance.pk)
            if tags.exists():
                raise serializers.ValidationError({"name": "A tag with this name already exists in this workspace."})
        else:
            raise serializers.ValidationError({"workspace": "You do not have access to this workspace."})

        return attrs

