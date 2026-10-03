from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.notifications.api.views import NotificationViewSet, NotificationListAPIView, NotificationSeenAPIView, \
    NotificationSeenAllAPIView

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

    path("", include(router.urls)),

]
