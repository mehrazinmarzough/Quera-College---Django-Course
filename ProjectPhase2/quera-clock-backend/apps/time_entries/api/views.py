from django.utils import timezone
from django.utils.dateparse import parse_datetime
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.time_entries.api.serializers import TimeEntrySerializer
from apps.time_entries.models import TimeEntry


class TimeEntryViewSet(viewsets.ModelViewSet):
    serializer_class = TimeEntrySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            TimeEntry.objects
            .filter(user=self.request.user)
            .select_related("workspace", "project", "user")
            .prefetch_related("tags")
        )

    @action(detail=False, methods=["post"])
    def start(self, request):
        data = request.data.copy()
        start_time = data.get("start_time")
        if not start_time:
            data["start_time"] = timezone.now()

        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        time_entry = serializer.save()

        return Response(data=self.get_serializer(time_entry).data,
                        status=status.HTTP_201_CREATED)

    @action(detail=False, methods=["get"])
    def running(self, request):
        time_entry = self.get_queryset().filter(end_time__isnull=True).first()
        if not time_entry:
            return Response(status=status.HTTP_204_NO_CONTENT)

        return Response(data=self.get_serializer(time_entry).data, status=status.HTTP_200_OK)

    @action(detail=True, methods=["post"])
    def stop(self, request, pk=None):
        time_entry = self.get_object()

        end_time = request.data.get("end_time")

        if end_time:
            end_time = parse_datetime(end_time)
            if end_time is None:
                raise ValidationError({
                    "end_time": "Datetime has wrong format."
                })
        else:
            end_time = timezone.now()

        if end_time <= time_entry.start_time:
            raise ValidationError({
                "end_time": "End time must be greater than start time."
            })

        time_entry.stop(end_time)

        serializer = self.get_serializer(time_entry)
        return Response(serializer.data, status=status.HTTP_200_OK)

