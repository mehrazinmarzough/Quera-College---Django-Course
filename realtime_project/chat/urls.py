from django.urls import path
from . import views

urlpatterns = [
    path("echo/", views.echo_test, name="echo_test"),
    path("<str:room_name>/", views.chat_room, name="chat_room"),
]
