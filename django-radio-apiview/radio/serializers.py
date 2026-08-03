from rest_framework import serializers

from .models import Host, Episode


class HostSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(write_only=True)
    episodes_count = serializers.SerializerMethodField()

    class Meta:
        model = Host
        fields = ["id", "name", "email", "joined_at", "episodes_count"]

    def get_episodes_count(self, obj):
        return obj.episodes.count()


class EpisodeSerializer(serializers.ModelSerializer):
    title = serializers.CharField(allow_blank=True)
    duration_seconds = serializers.IntegerField(min_value=1)
    host_name = serializers.CharField(source="host.name", read_only=True)
    token = serializers.CharField(source="secret_token", write_only=True)
    is_long_title = serializers.SerializerMethodField()

    class Meta:
        model = Episode
        fields = [
            "id",
            "title",
            "host",
            "host_name",
            "duration_seconds",
            "level",
            "token",
            "is_long_title",
            "created_at",
        ]

    def validate_title(self, value):
        if not value.strip():
            raise serializers.ValidationError("Title cannot be blank.")
        return value

    def validate(self, attrs):
        # For PUT/PATCH when client sends an empty body.
        if self.instance is not None and not self.initial_data:
            raise serializers.ValidationError("At least one field must be provided.")
        return attrs

    def get_is_long_title(self, obj):
        return len(obj.title) > 15
