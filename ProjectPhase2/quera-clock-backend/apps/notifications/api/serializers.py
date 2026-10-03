from rest_framework import serializers

from apps.notifications.models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    message = serializers.SerializerMethodField()
    type = serializers.SerializerMethodField()
    is_seen = serializers.SerializerMethodField()
    meta = serializers.SerializerMethodField()

    level = serializers.SerializerMethodField()
    delete_on_seen = serializers.SerializerMethodField()
    action_url = serializers.SerializerMethodField()
    entity_type = serializers.SerializerMethodField()
    entity_id = serializers.SerializerMethodField()

    class Meta:
        model = Notification
        fields = ["id", "type", "title",
                  "message", "body", "level",
                  "created_at", "is_read", "is_seen",
                  "delete_on_seen", "action_url", "entity_type",
                  "entity_id", "meta"]
        read_only_fields = ["id", "type", "title",
                            "message", "body", "level",
                            "created_at", "is_read", "is_seen",
                            "delete_on_seen", "action_url", "entity_type",
                            "entity_id", "meta"]

    def get_message(self, obj):
        return obj.body

    def get_type(self, obj):
        return obj.event_type

    def get_is_seen(self, obj):
        return obj.is_read

    def get_meta(self, obj):
        if obj.meta is None:
            return {}

        return obj.meta

    def get_level(self, obj):
        return "info"

    def get_delete_on_seen(self, obj):
        return False

    def get_action_url(self, obj):
        return None

    def get_entity_type(self, obj):
        return None

    def get_entity_id(self, obj):
        return None