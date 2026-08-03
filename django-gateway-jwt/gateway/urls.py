from django.urls import path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from .views import MeAPIView, SecureAPIView

urlpatterns = [
    path("me/", MeAPIView.as_view(), name="me"),
    path("secure/", SecureAPIView.as_view(), name="secure"),
]
