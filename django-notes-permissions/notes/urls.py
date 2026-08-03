from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import NoteViewSet, MeAPIView


router = DefaultRouter()
router.register(r"notes", NoteViewSet, basename="note")

urlpatterns = [
    path("me/", MeAPIView.as_view(), name="me"),
    path("", include(router.urls)),
]
