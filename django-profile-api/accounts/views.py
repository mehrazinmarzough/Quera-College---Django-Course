from django.shortcuts import get_object_or_404

from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Profile


@api_view(["GET", "PUT", "DELETE"])
def profile_detail(request, id):
    profile = get_object_or_404(Profile, pk=id)
    if request.method == "GET":

        return Response(
            data={
                "id": id,
                "username": profile.username,
                "email": profile.email,
                "bio": profile.bio,
                "avatar_url": profile.avatar_url,
                "is_active": profile.is_active,
                "date_joined": profile.date_joined},
            status=200
        )
    elif request.method == "PUT":
        bio = request.data.get('bio')
        avatar_url = request.data.get('avatar_url')
        if not bio and not avatar_url:
            return Response(data={
                "error": "At least one of 'bio' or 'avatar_url' is required"},
                status=400)

        if avatar_url:
            if not (avatar_url.startswith("http://") or avatar_url.startswith("https://")):
                return Response(data={
                    "error": "Invalid 'avatar_url'"},
                    status=400)
        if bio:
            profile.bio = bio
            profile.save()

        profile.avatar_url = avatar_url
        profile.save()
        data = {"id": id,
                "username": profile.username,
                "email": profile.email,
                "bio": profile.bio,
                "avatar_url": profile.avatar_url,
                "is_active": profile.is_active,
                "date_joined": profile.date_joined}
        return Response(data={
            "message": "Profile updated successfully",
            "data": data},
            status=200)

    elif request.method == "DELETE":
        profile = get_object_or_404(Profile, pk=id)
        profile.is_active = False
        profile.save()
        return Response(data={}, status=204)
