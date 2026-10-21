import time

from django.utils import timezone
from rest_framework import serializers

from apps.time_entries.models import TimeEntry
from apps.workspaces.models import WorkspaceMembership


class TimeEntrySerializer(serializers.ModelSerializer):
    duration_seconds = serializers.IntegerField(read_only=True)
    start_time_ms = serializers.SerializerMethodField()
    end_time_ms = serializers.SerializerMethodField()
    server_now_ms = serializers.SerializerMethodField()
    project_details = serializers.SerializerMethodField()
    tag_details = serializers.SerializerMethodField()

    class Meta:
        model = TimeEntry
        fields = (
            "id", "workspace", "user", "project", "project_details",
            "tags", "tag_details", "description", "start_time", "start_time_ms",
            "end_time", "end_time_ms", "server_now_ms", "duration", "duration_seconds",
            "is_billable", "created_at", "updated_at"
        )
        read_only_fields = (
            "id", "user", "project_details", "tag_details",
            "start_time_ms", "end_time_ms", "server_now_ms",
            "duration", "duration_seconds",
            "created_at", "updated_at"
        )

    def to_internal_value(self, data):
        if hasattr(data, 'copy'):
            data = data.copy()

        workspace_id = data.get("workspace_id")
        workspace = data.get("workspace")
        if workspace_id and not workspace:
            data["workspace"] = workspace_id

        project_id = data.get("project_id")
        project = data.get("project")
        if project_id and not project:
            data["project"] = project_id

        return super().to_internal_value(data)

    def get_start_time_ms(self, obj):
        if obj.start_time is None:
            return None
        return int(obj.start_time.timestamp() * 1000)

    def get_end_time_ms(self, obj):
        if obj.end_time is None:
            return None
        return int(obj.end_time.timestamp() * 1000)

    def get_server_now_ms(self, obj):
        milliseconds = int(timezone.now().timestamp() * 1000)
        return milliseconds

    def get_project_details(self, obj):
        if obj.project is None:
            return None

        if obj.project.client is None:
            client_name = None
        else:
            client_name = obj.project.client.name

        res = {
            "id": str(obj.project.id),
            "name": obj.project.name,
            "is_deleted": obj.project.is_deleted,
            "client_name": client_name
        }

        return res

    def get_tag_details(self, obj):
        res = []
        tags = obj.tags.all()
        for tag in tags:
            res.append({
                "id": str(tag.id),
                "name": tag.name,
                "color": tag.color,
                "is_deleted": tag.is_deleted
            })

        return res

    def create(self, validated_data):
        tags = validated_data.pop("tags", [])
        request = self.context["request"]

        entry = TimeEntry.objects.create(
            user=request.user,
            **validated_data,
        )

        entry.tags.set(tags)

        return entry

    def validate(self, attrs):
        if self.instance is None:
            # create mode
            start_time = attrs.get("start_time")
            end_time = attrs.get("end_time")
            project = attrs.get("project")
            workspace = attrs.get("workspace")
            tags = attrs.get("tags")
        else:
            # update mode
            start_time = attrs.get("start_time", self.instance.start_time)
            end_time = attrs.get("end_time", self.instance.end_time)
            project = attrs.get("project", self.instance.project)
            workspace = attrs.get("workspace", self.instance.workspace)
            tags = attrs.get("tags", self.instance.tags)

        user = self.context.get('request').user
        membership = WorkspaceMembership.objects.filter(workspace=workspace, user=user).first()

        if membership and membership.is_active:
            if not end_time:
                # is there other time entries with end time
                other_time_entry = workspace.time_entries.filter(end_time__isnull=True).first()
                if other_time_entry:
                    raise serializers.ValidationError({"end_time": "You already have a running time entry in this workspace."})
            if end_time and end_time <= start_time:
                raise serializers.ValidationError({"end_time": "End time must be greater than start time."})

            if project:
                if project.workspace != workspace:
                    raise serializers.ValidationError({"project": "Selected project does not belong to this workspace."})

            if tags:
                for tag in tags:
                    if tag.workspace != workspace:
                        raise serializers.ValidationError({"tags": "All selected tags must belong to the same workspace."})
        else:
            raise serializers.ValidationError({"workspace": "You do not have access to this workspace."})

        return attrs
