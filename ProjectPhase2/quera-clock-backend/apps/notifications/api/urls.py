from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.notifications.api.views import NotificationViewSet, NotificationListAPIView, NotificationSeenAPIView, \
    NotificationSeenAllAPIView, NotificationStreamTokenAPIView, notification_stream

router = DefaultRouter()
router.register(
    "",
    NotificationViewSet,
    basename="notifications",
)

urlpatterns = [
    path(
        "list/",
        NotificationListAPIView.as_view(),
        name="notification-list",
    ),
    path(
        "seen/",
        NotificationSeenAPIView.as_view(),
        name="notification-seen",
    ),
    path(
        "seen/all/",
        NotificationSeenAllAPIView.as_view(),
        name="notification-seen-all",
    ),

    path("stream-token/",
         NotificationStreamTokenAPIView.as_view(),
         name="stream-token"),

    path("stream/",
         notification_stream,
         name="stream"),

    path("", include(router.urls)),

]
