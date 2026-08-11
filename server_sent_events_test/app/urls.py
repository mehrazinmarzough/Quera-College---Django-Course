from django.urls import path
from processing import views

urlpatterns = [
    path("upload/", views.upload_file, name="upload_file"),
    path("progress/<int:upload_id>/", views.stream_progress, name="stream_progress"),
]
