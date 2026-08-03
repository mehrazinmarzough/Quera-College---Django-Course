from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

from .models import ApiKey
from django.contrib.auth import get_user_model

User = get_user_model()


class ApiKeyAuthentication(BaseAuthentication):

    header_name = "HTTP_X_API_KEY"

    def authenticate(self, request):
        api_key = request.META.get(self.header_name)
        if not api_key:
            return None

        try:
            api_key_obj = ApiKey.objects.get(key=api_key)
        except ApiKey.DoesNotExist:
            raise AuthenticationFailed("API key is invalid.")

        return (api_key_obj.user, api_key)

    def authenticate_header(self, request):
        return "ApiKey"

