from rest_framework import serializers

from .models import Host, Episode


class HostSerializer(serializers.ModelSerializer):
    episodes_count = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Host
        fields = ["id", "name", "email", "joined_at", "episodes_count"]
        extra_kwargs = {
            "id": {"read_only": True},
            "email": {"write_only": True},
            "joined_at": {"read_only": True},
        }

    def get_episodes_count(self, obj):
        return obj.episodes.count()


class EpisodeSerializer(serializers.ModelSerializer):
    host_name = serializers.CharField(source="host.name", read_only=True)
    token = serializers.CharField(source="secret_token", write_only=True)
    is_long_title = serializers.SerializerMethodField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = Episode
        fields = ["id", "title", "host", "host_name", "duration_seconds", "level", "token", "is_long_title", "created_at"]
        extra_kwargs = {
            "id": {"read_only": True},
            "duration_seconds": {"required": True, "min_value": 1},
            "created_at": {"read_only": True},
        }

    def get_is_long_title(self, obj):
        return len(obj.title.strip()) > 15

    def validate(self, attrs):
        if not attrs:
            raise serializers.ValidationError({"non_field_errors": "At least one field must be provided."}, code=400)
        return attrs

    def validate_title(self, value):
        if len(value.strip())==0:
            raise serializers.ValidationError("Title cannot be blank.")
        return value
