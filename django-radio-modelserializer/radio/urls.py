from django.urls import path

from . import views

app_name = "radio"

urlpatterns = [
    path("hosts/", views.host_list_create, name="host_list_create"),
    path("episodes/", views.episode_list_create, name="episode_list_create"),
    path("episodes/<int:id>/", views.episode_detail, name="episode_detail"),
]
