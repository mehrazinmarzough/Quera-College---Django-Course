from django.db.models import Q

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Note
from .serializers import NoteSerializer
from .permissions import IsOwnerOrPublicReadOnly


class NoteViewSet(viewsets.ModelViewSet):
    serializer_class = NoteSerializer
    queryset = Note.objects.all().order_by("-created_at")

    def get_permissions(self):
        action = self.action

        if action == "list":
            return [AllowAny()]
        elif action == "create":
            return [IsAuthenticated()]
        elif action in ("retrieve", "update", "partial_update", "destroy", "archive"):
            return [IsOwnerOrPublicReadOnly()]

        return super().get_permissions()

    def get_queryset(self):
        action = self.action
        user = self.request.user
        qs = self.queryset
        if action == "list":
            qs = qs.exclude(is_archived=True)
            if not user.is_authenticated:
                qs = qs.filter(visibility=Note.VISIBILITY_PUBLIC)
            else:
                qs = qs.filter(Q(visibility=Note.VISIBILITY_PUBLIC) | Q(owner=user))
        if action == "retrieve":
            if not user.is_authenticated:
                qs = qs.exclude(visibility=Note.VISIBILITY_PRIVATE)

        return qs

    def perform_create(self, serializer):
        user = self.request.user
        serializer.save(owner=user,is_archived=False)

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.is_archived:
            raise ValidationError(detail={"non_field_errors": ["Archived notes cannot be modified."]}, code=status.HTTP_400_BAD_REQUEST)
        return super().update(request, args, kwargs)

    def partial_update(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.is_archived:
            raise ValidationError(detail={"non_field_errors": ["Archived notes cannot be modified."]},
                                  code=status.HTTP_400_BAD_REQUEST)
        return super().partial_update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.is_archived:
            raise ValidationError({"non_field_errors": ["Archived notes cannot be deleted."]})
        return super().destroy(request, *args, **kwargs)

    @action(detail=True, methods=["post"], url_path="archive")
    def archive(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.is_archived:
            raise ValidationError(detail={"non_field_errors": ["Note is already archived."]}, code=status.HTTP_400_BAD_REQUEST)

        instance.is_archived = True
        instance.save()
        serializer = self.get_serializer(instance)
        return Response(serializer.data, status=status.HTTP_200_OK)

class MeAPIView(APIView):
    """Return current user info (only for authenticated users)."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({"username": request.user.username})
