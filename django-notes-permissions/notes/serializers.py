from rest_framework import serializers

from .models import Note


class NoteSerializer(serializers.ModelSerializer):
    owner = serializers.CharField(source="owner.username", read_only=True)

    class Meta:
        model = Note
        fields = [
            "id",
            "title",
            "body",
            "visibility",
            "is_archived",
            "owner",
            "created_at",
        ]
        read_only_fields = ["id", "is_archived", "owner", "created_at"]
