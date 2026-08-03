from django.shortcuts import get_object_or_404

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .models import Host, Episode
from .serializers import HostSerializer, EpisodeSerializer


@api_view(["GET", "POST"])
def host_list_create(request):
    if request.method == "GET":
        hosts = Host.objects.all().order_by("id")
        return Response(HostSerializer(hosts, many=True).data, status=status.HTTP_200_OK)

    serializer = HostSerializer(data=request.data)
    if serializer.is_valid():
        host = serializer.save()
        return Response(HostSerializer(host).data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET", "POST"])
def episode_list_create(request):
    if request.method == "GET":
        episodes = Episode.objects.select_related("host").all().order_by("id")
        return Response(EpisodeSerializer(episodes, many=True).data, status=status.HTTP_200_OK)

    serializer = EpisodeSerializer(data=request.data)
    if serializer.is_valid():
        episode = serializer.save()
        return Response(EpisodeSerializer(episode).data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET", "PUT", "PATCH"])
def episode_detail(request, id):
    episode = get_object_or_404(Episode.objects.select_related("host"), id=id)

    if request.method == "GET":
        return Response(EpisodeSerializer(episode).data, status=status.HTTP_200_OK)

    serializer = EpisodeSerializer(
        instance=episode,
        data=request.data,
        partial=(request.method == "PATCH"),
    )
    if serializer.is_valid():
        episode = serializer.save()
        return Response(EpisodeSerializer(episode).data, status=status.HTTP_200_OK)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
