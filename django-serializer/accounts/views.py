from django.shortcuts import get_object_or_404

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .models import UserProfile
from .serializers import ProfileSerializer


@api_view(["POST"])
def profile_create(request):
    serializer = ProfileSerializer(data=request.data)
    if serializer.is_valid():
        profile = serializer.save()
        return Response(ProfileSerializer(profile).data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET", "PUT", "PATCH"])
def profile_detail(request, id):
    profile = get_object_or_404(UserProfile, id=id)

    if request.method == "GET":
        return Response(ProfileSerializer(profile).data, status=status.HTTP_200_OK)

    serializer = ProfileSerializer(
        instance=profile,
        data=request.data,
        partial=(request.method == "PATCH"),
    )
    if serializer.is_valid():
        profile = serializer.save()
        return Response(ProfileSerializer(profile).data, status=status.HTTP_200_OK)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
