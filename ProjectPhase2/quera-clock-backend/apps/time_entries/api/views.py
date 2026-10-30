from collections import defaultdict

from django.db.models import Q
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.time_entries.api.serializers import TimeEntrySerializer
from apps.time_entries.models import TimeEntry

from core.cache import (
    request_cache_key,
    get_cached_response,
    set_cached_response,
    bump_user_cache_version,
)


class TimeEntryViewSet(viewsets.ModelViewSet):
    serializer_class = TimeEntrySerializer
    permission_classes = [IsAuthenticated]
    cache_namespace = "timesheet"

    def get_queryset(self):
        qs = (
            TimeEntry.objects
            .filter(user=self.request.user)
            .select_related("workspace", "project", "user", "project__client")
            .prefetch_related("tags")
        )

        workspace = self.request.query_params.get("workspace")
        if workspace:
            qs = qs.filter(workspace=workspace)
        project = self.request.query_params.get("project")
        project_id = self.request.query_params.get("project_id")
        if not project and project_id:
            project = project_id
        if project:
            qs = qs.filter(project=project)
        client = self.request.query_params.get("client")
        client_id = self.request.query_params.get("client_id")
        if not client and client_id:
            client = client_id
        if client:
            qs = qs.filter(project__client=client)
        search = self.request.query_params.get("search")
        if search:
            qs = qs.filter(Q(description__icontains=search) | Q(project__name__icontains=search) | Q(tags__name__icontains=search))
        status = self.request.query_params.get("status")
        if status == "running":
            qs = qs.filter(end_time__isnull=True)
        if status == "ended":
            qs = qs.filter(end_time__isnull=False)
        started_after = self.request.query_params.get("started_after")
        if started_after:
            started_after = parse_datetime(started_after)
            if started_after:
                qs = qs.filter(start_time__gte=started_after)
        started_before = self.request.query_params.get("started_before")
        if started_before:
            started_before = parse_datetime(started_before)
            if started_before:
                qs = qs.filter(start_time__lte=started_before)
        tags_list = self.request.query_params.getlist("tags")
        tag = self.request.query_params.get("tag")
        tag_id = self.request.query_params.get("tag_id")
        if not tags_list and tag:
            tags_list = [tag]
        if not tags_list and tag_id:
            tags_list = [tag_id]
        if tags_list:
            final_tags = []
            for t in tags_list:
                final_tags.extend([x.strip() for x in t.split(",") if x.strip()])

            if final_tags:
                qs = qs.filter(tags__in=final_tags).distinct()

        ordering = self.request.query_params.get("ordering")
        if ordering in ("start_time", "-start_time", "created_at", "-created_at"):
            qs = qs.order_by(ordering)
        else:
            qs = qs.order_by("-start_time")

        return qs

    @action(detail=False, methods=["post"])
    def start(self, request):
        data = request.data.copy()
        start_time = data.get("start_time")
        if not start_time:
            data["start_time"] = timezone.now()

        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        time_entry = serializer.save()

        bump_user_cache_version(time_entry.user.id, self.cache_namespace)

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

        bump_user_cache_version(time_entry.user.id, self.cache_namespace)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def list(self, request, *args, **kwargs):
        return self.grouped(request)

    @action(detail=False, methods=["get"])
    def grouped(self, request):
        user_id = request.user.id
        namespace = self.cache_namespace
        params = request.query_params
        key = request_cache_key(user_id, namespace, params)
        cached_payload = get_cached_response(key)
        if cached_payload:
            return Response(cached_payload)

        entries = self.get_queryset()

        serialized_entries = TimeEntrySerializer(
            entries,
            many=True,
            context=self.get_serializer_context(),
        ).data

        grouped_entries = defaultdict(list)

        for entry in serialized_entries:
            date = entry["start_time"][:10]
            grouped_entries[date].append(entry)

        groups = []

        for date in grouped_entries.keys():
            day_entries = grouped_entries[date]

            total_ms = sum(
                (entry.get("duration_seconds") or 0) * 1000
                for entry in day_entries
            )

            groups.append({
                "key": date,
                "week_start": date,
                "week_end": date,
                "total_ms": total_ms,
                "days": [
                    {
                        "key": date,
                        "date": date,
                        "total_ms": total_ms,
                        "entries": day_entries,
                    }
                ],
            })

        server_now = timezone.now()

        payload = {
            "items_per_page": 10,
            "current_page_items_count": len(serialized_entries),
            "total_items": len(serialized_entries),
            "offset": 0,
            "next_offset": None,
            "has_more": False,
            "server_now_ms": int(server_now.timestamp() * 1000),
            "server_now": server_now.isoformat(),
            "groups": groups,
        }

        set_cached_response(key, payload)
        return Response(payload)

    def perform_create(self, serializer):
        instance = serializer.save()
        user_id = instance.user.id
        bump_user_cache_version(user_id, self.cache_namespace)

    def perform_update(self, serializer):
        instance = serializer.save()
        user_id = instance.user.id
        bump_user_cache_version(user_id, self.cache_namespace)

    def perform_destroy(self, instance):
        user_id = instance.user.id
        instance.delete()
        bump_user_cache_version(user_id, self.cache_namespace)
