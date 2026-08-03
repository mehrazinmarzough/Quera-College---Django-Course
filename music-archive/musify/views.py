from django.http import JsonResponse
from django.http.multipartparser import MultiPartParser
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from musify.models import Music, Singer


def serialize_music(music):
    return {
        "id": music.id,
        "title": music.title,
        "singer": {
            "id": music.singer.id,
            "name": music.singer.name,
        },
        "description": music.description,
        "year": int(music.year) if music.year else None,
        "file": music.file.url if music.file else None
    }


@csrf_exempt
@require_http_methods(['POST', 'GET'])
def list_create_view(request):
    if request.method == 'POST':
        text_data, file_data = MultiPartParser(
            request.META, request, request.upload_handlers
        ).parse()

        required_fields = ['title', 'singer']
        if not all(field in text_data for field in required_fields):
            return JsonResponse({"error": "Missing required fields."}, status=400)

        singer_name = text_data.get('singer')
        try:
            singer = Singer.objects.get(name__iexact=singer_name)
        except Singer.DoesNotExist:
            singer_name = singer_name.title()
            singer = Singer(name=singer_name)
            singer.save()

        title = text_data.get('title')
        music_file = file_data.get('music_file')
        description = text_data.get('description')
        year = text_data.get('year')

        music = Music(title=title, singer=singer, file=music_file, description=description, year=year)
        music.save()

        serialized_music = serialize_music(music)

        return JsonResponse(data=serialized_music, status=201)

    else:
        singer_name = request.GET.get('singer')
        title = request.GET.get('title')
        year = request.GET.get('year')

        musics = Music.objects.all()

        if title:
            musics = musics.filter(title__icontains=title)
        if singer_name:
            musics = musics.filter(singer__name__icontains=singer_name)
        if year:
            musics = musics.filter(year__exact=year)

        serialized_musics = []
        for music in musics:
            serialized_music = serialize_music(music)
            serialized_musics.append(serialized_music)

        return JsonResponse(data=serialized_musics, safe=False, status=200)


@csrf_exempt
@require_http_methods(['GET', 'PUT', 'PATCH', 'DELETE'])
def retrieve_update_delete_view(request, pk):
    try:
        music = Music.objects.get(pk=pk)
    except Music.DoesNotExist:
        return JsonResponse(data={
                "error": "Music not found."
            }, status=404)

    if request.method == 'GET':
        serialized_music = serialize_music(music)
        return JsonResponse(serialized_music)
    elif request.method == 'PUT':
        return _put_method(request, music)
    elif request.method == 'PATCH':
        return _patch_method(request, music)
    elif request.method == 'DELETE':
        music.delete()
        return JsonResponse({}, status=204)
    else:
        return JsonResponse(data={}, status=405)


def _put_method(request, music):
    text_data, file_data = MultiPartParser(
        request.META, request, request.upload_handlers
    ).parse()

    required_fields = ['title', 'singer']
    if not all(field in text_data for field in required_fields):
        return JsonResponse({"error": "Missing required fields."}, status=400)

    singer_name = text_data.get('singer')
    singer = Singer.objects.filter(name__iexact=singer_name).first()
    if not singer:
        singer = Singer.objects.create(name=singer_name.title())

    music_file = file_data.get('music_file')
    if not music_file:
        music_file = None

    title = text_data.get('title')
    year = text_data.get('year')
    description = text_data.get('description')

    music.title = title
    music.singer = singer

    music.year = year
    music.description = description
    music.file = music_file

    music.save()

    serialized_music = serialize_music(music)

    return JsonResponse(data={
        "message": "Music updated successfully.",
        "music": serialized_music
    })


def _patch_method(request, music):
    text_data, file_data = MultiPartParser(
        request.META, request, request.upload_handlers
    ).parse()

    singer_name = text_data.get('singer')
    if singer_name:
        singer = Singer.objects.filter(name__iexact=singer_name).first()
        if not singer:
            singer = Singer.objects.create(name=singer_name.title())
        music.singer = singer

    music_file = file_data.get('music_file')
    title = text_data.get('title')
    year = text_data.get('year')
    description = text_data.get('description')

    if title:
        music.title = title
    if year:
        music.year = year
    if description:
        music.description = description
    if music_file:
        music.file = music_file

    music.save()

    serialized_music = serialize_music(music)

    return JsonResponse(data={
        "message": "Music updated successfully.",
        "music": serialized_music
    })
