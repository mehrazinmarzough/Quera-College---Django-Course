from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import Host, Episode
from .serializers import HostSerializer, EpisodeSerializer


class HostListCreateAPIView(APIView):
    def get(self, request):
        hosts = Host.objects.all()
        serialized = HostSerializer(hosts, many=True)
        return Response(serialized.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = HostSerializer(data=request.data)

        if serializer.is_valid():
            host = serializer.save()
            return Response(
                {
                    "message": "Host created successfully",
                    "data": HostSerializer(host).data
                },
                status=status.HTTP_201_CREATED,
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        


class EpisodeListCreateAPIView(APIView):
    def get(self, request):
        episodes = Episode.objects.all()
        serialized = EpisodeSerializer(episodes, many=True)
        return Response(data=serialized.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = EpisodeSerializer(data=request.data)
        
        if serializer.is_valid():
            episode = serializer.save()
            return Response(
                {
                    "message": "Episode created successfully",
                    "data": EpisodeSerializer(episode).data
                },
                status=status.HTTP_201_CREATED,
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        


class EpisodeDetailAPIView(APIView):
    def get_object(self, id):
        epiosde = get_object_or_404(Episode, pk=id)
        return epiosde

    def get(self, request, id):
        episode = self.get_object(id=id)
        return Response(data=EpisodeSerializer(episode).data, status=status.HTTP_200_OK)

    def _update(self, request, id, partial:bool):
        episode = self.get_object(id=id)
        serializer = EpisodeSerializer(instance=episode, data=request.data, partial=partial)
        if serializer.is_valid():
            episode = serializer.save()
            return Response(data={
                "message": "Episode updated successfully",
                "data": EpisodeSerializer(episode).data}, status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def put(self, request, id):
        return self._update(request=request, id=id, partial=False)
        
    def patch(self, request, id):
        return self._update(request=request, id=id, partial=True)
