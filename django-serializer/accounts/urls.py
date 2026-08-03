from django.urls import path

from . import views

app_name = "accounts"

urlpatterns = [
    path("profiles/", views.profile_create, name="profile_create"),
    path("profiles/<int:id>/", views.profile_detail, name="profile_detail"),
]
