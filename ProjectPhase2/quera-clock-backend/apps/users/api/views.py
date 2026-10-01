from django.contrib.auth import authenticate
from rest_framework import generics, status
from rest_framework.generics import get_object_or_404
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView

from apps.users.api.serializers import (
    LoginSerializer,
    PasswordChangeSerializer,
    RegisterSerializer,
    UserSerializer,
)
from apps.users.api.throttles import AuthRateThrottle
from apps.users.models import User


class RegisterAPIView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]
    throttle_classes = [AuthRateThrottle]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.save()

        refresh = RefreshToken.for_user(user)
        user_data = UserSerializer(user, context={"request": request}).data
        user_data['refresh'] = str(refresh)
        user_data['access'] = str(refresh.access_token)

        return Response(user_data, status=status.HTTP_201_CREATED)


class LoginAPIView(APIView):
    permission_classes = [AllowAny]
    serializer_class = LoginSerializer
    throttle_classes = [AuthRateThrottle]

    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        refresh = RefreshToken.for_user(user)
        return Response({
            "refresh": str(refresh),
            "access": str(refresh.access_token),
        })


class RefreshAPIView(TokenRefreshView):
    permission_classes = [AllowAny]


class LogoutAPIView(APIView):

    def post(self, request):
        refresh = request.data.get("refresh")
        if not refresh:
            return Response(
                status=status.HTTP_204_NO_CONTENT,
            )

        try:
            token = RefreshToken(refresh)
            token.blacklist()
        except Exception:
            return Response(
                {"refresh": ["Invalid token."]},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(status=status.HTTP_204_NO_CONTENT)


class MeAPIView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer

    def get_object(self):
        user = self.request.user
        return user


class ProfilePictureAPIView(APIView):
    parser_classes = [MultiPartParser, FormParser]
    serializer_class = UserSerializer

    def post(self, request):
        profile_picture = request.data.get('profile_picture')
        if not profile_picture:
            return Response(data={"profile_picture": "This file is required."},
                            status=status.HTTP_400_BAD_REQUEST)

        user = request.user
        user.profile_picture = profile_picture
        user.save()
        serializer = self.serializer_class(instance=user, context={"request": request})
        return Response(data=serializer.data, status=status.HTTP_200_OK)

    def delete(self, request):
        user = request.user
        if user.profile_picture:
            user.profile_picture.delete(save=False)
            user.save()

        serializer = self.serializer_class(instance=user, context={"request": request})
        return Response(data=serializer.data, status=status.HTTP_200_OK)


class PasswordChangeAPIView(APIView):
    serializer_class = PasswordChangeSerializer

    def patch(self, request):
        serializer = self.serializer_class(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)

        new_password = serializer.validated_data["new_password"]
        user = request.user
        user.set_password(new_password)
        user.save()

        return Response(data={"detail": "Password changed."}, status=status.HTTP_200_OK)


class UserSearchAPIView(APIView):
    serializer_class = UserSerializer

    def get(self, request):
        mobile = request.query_params.get('mobile')
        if not mobile:
            return Response(data={"mobile": "This query parameter is required."},
                            status=status.HTTP_400_BAD_REQUEST)

        try:
            user = User.objects.get(mobile=mobile)
        except User.DoesNotExist:
            return Response(data="User not found.",
                            status=status.HTTP_404_NOT_FOUND)

        serializer = self.serializer_class(instance=user)
        return Response(data=serializer.data, status=status.HTTP_200_OK)
