from django.urls import path

from .views import HostListCreateAPIView, EpisodeListCreateAPIView, EpisodeDetailAPIView

app_name = "radio"

urlpatterns = [
    path("hosts/", HostListCreateAPIView.as_view(), name="hosts"),
    path("episodes/", EpisodeListCreateAPIView.as_view(), name="episodes"),
    path("episodes/<int:id>/", EpisodeDetailAPIView.as_view(), name="episode_detail"),
]
