from rest_framework.permissions import BasePermission, SAFE_METHODS

from notes.models import Note


class IsOwnerOrPublicReadOnly(BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS and obj.visibility == Note.VISIBILITY_PUBLIC:
            return True
        elif obj.owner == request.user:
            return True
        else:
            return False
