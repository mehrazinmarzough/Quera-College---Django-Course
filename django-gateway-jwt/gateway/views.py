from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from rest_framework_simplejwt.authentication import JWTAuthentication

from .authentication import ApiKeyAuthentication


class MeAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        return Response(data={"username": user.username}, status=status.HTTP_200_OK)


class SecureAPIView(APIView):
    authentication_classes = [ApiKeyAuthentication, JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        if user.is_authenticated:
            if type(request.auth) == str:
                auth_type = "api_key"
                auth = request.META.get(f"{ApiKeyAuthentication.header_name}")
            else:
                auth_type = "jwt"
                auth = str(request.auth)  # token object

            return Response(data=
                            {
                              "username": user.username,
                              "auth_type": auth_type,
                              "auth": auth
                            }, status=status.HTTP_200_OK)
