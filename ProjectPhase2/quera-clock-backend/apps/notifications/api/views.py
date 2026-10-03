from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.notifications.api.serializers import NotificationSerializer
from apps.notifications.models import Notification


class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = NotificationSerializer
    # pagination_class = ...

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)

    @action(detail=True, methods=["post"])
    def mark_read(self, request, pk=None):
        notification = self.get_queryset().filter(pk=pk).first()

        if notification is None:
            return Response(
                {"detail": "Notification not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        notification.is_read = True
        notification.save(update_fields=["is_read"])

        return Response(
            self.get_serializer(notification).data,
            status=status.HTTP_200_OK,
        )

    @action(detail=False, methods=["post"])
    def mark_all_read(self, request):
        unread = self.get_queryset().filter(is_read=False)
        count = unread.count()
        unread.update(is_read=True)

        return Response(
            {"updated": count},
            status=status.HTTP_200_OK,
        )

    @action(detail=False, methods=["get"])
    def unread_count(self, request):
        count = self.get_queryset().filter(is_read=False).count()

        return Response(
            {"unread_count": count},
            status=status.HTTP_200_OK,
        )


class NotificationListAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        notifications = Notification.objects.filter(user=user)
        count = notifications.count()
        is_not_read = notifications.filter(is_read=False).count()

        return Response(data={
            "count": count,
            "unread_count": is_not_read,
            "notifications": NotificationSerializer(notifications, many=True).data
        }, status=status.HTTP_200_OK)


class NotificationSeenAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        pk = request.data.get("id")
        notification = Notification.objects.filter(user=request.user, pk=pk).first()
        if notification:
            notification.is_read = True
            notification.save()
            return Response(data={"updated": 1}, status=status.HTTP_200_OK)
        else:
            return Response(data={"updated": 0}, status=status.HTTP_200_OK)


class NotificationSeenAllAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        unread_notifications = Notification.objects.filter(user=user, is_read=False)
        count = unread_notifications.count()
        unread_notifications.update(is_read=True)

        return Response(data={"updated": count}, status=status.HTTP_200_OK)
