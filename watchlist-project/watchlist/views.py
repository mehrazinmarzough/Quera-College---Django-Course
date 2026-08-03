import json

from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from watchlist.models import WatchItem


def list_create_view(request):
    if request.method == 'GET':
        items = WatchItem.objects.order_by('-created_at')
        return render(request, 'list_create.html', {'items': items})

    elif request.method == 'POST':
        title = request.POST.get('title')
        item_type = request.POST.get('type')
        poster = request.FILES.get('poster')
        url = request.POST.get('url')
        is_watched = bool(request.POST.get('is_watched'))

        item = WatchItem.objects.create(title=title, type=item_type, poster=poster, url=url, is_watched=is_watched)
        if item:
            item.save()
            message = "آیتم جدید با موفقیت اضافه شد!"
            items = WatchItem.objects.order_by('-created_at')
            return render(request, 'list_create.html',
                          {
                              'message': message,
                              'items': items
                          })


def detail_view(request, pk):
    item = get_object_or_404(WatchItem, pk=pk)
    return render(request, 'detail_item.html', {'item': item})


def update_view(request, pk):
    item = get_object_or_404(WatchItem, pk=pk)
    return render(request, 'update_item.html', {'item': item})


@csrf_exempt
@require_http_methods(["PUT", "PATCH"])
def update_api_view(request, pk: int) -> JsonResponse:
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({
            'message': 'فرمت JSON نامعتبر است!',
            'is_ok': False
        }, status=400)

    if request.method == 'PUT':
        response = _put_update_api_view(data, pk)
    else:
        response = _patch_update_api_view(data, pk)

    return response


def _put_update_api_view(data, pk):
    required_fields = ['title', 'type']
    for field in required_fields:
        if field not in data or data[field] is None:
            return JsonResponse({
                'message': "امکان ذخیره آیتم بدون وارد کردن «عنوان» و «نوع» وجود ندارد.",
                'is_ok': False
            }, status=400)
        if isinstance(data[field], str) and not data[field].strip():
            return JsonResponse({
                'message': "امکان ذخیره آیتم بدون وارد کردن «عنوان» و «نوع» وجود ندارد.",
                'is_ok': False
            }, status=400)

    watchItem = get_object_or_404(WatchItem, pk=pk)

    title = data['title']
    item_type = data['type']    # از نام 'type' به صورت متغیر محلی استفاده نکن؛ اینجا نگه‌دارنده است
    poster = data.get('poster')
    url = data.get('url')
    is_watched = data.get('is_watched', False)

    watchItem.title = title
    watchItem.type = item_type
    if poster is not None:
        watchItem.poster = poster
    if url is not None:
        watchItem.url = url
    watchItem.is_watched = bool(is_watched)

    watchItem.save()

    return JsonResponse({
        'message': "آیتم موردنظر با موفقیت به‌روزرسانی شد!",
        'is_ok': True
    }, status=200)


def _patch_update_api_view(data, pk):
    required_fields = ['is_watched']
    if not all(field in data for field in required_fields):
        return JsonResponse(data={
            'message': "درخواست نامعتبر است.",
            'is_ok': False
        }, status=400)

    watchItem = get_object_or_404(WatchItem, pk=pk)

    watchItem.is_watched = data['is_watched']

    watchItem.save()

    return JsonResponse(data={
        'message': "وضعیت مشاهده با موفقیت به‌روزرسانی شد.",
        'is_ok': True
    }, status=200)


@require_http_methods('GET')
def delete_view(request, pk):
    item = get_object_or_404(WatchItem, pk=pk)
    return render(request, 'delete_item.html', {'item': item})


@require_http_methods('DELETE')
def delete_api_view(request, pk: int) -> JsonResponse:
    try:
        item = WatchItem.objects.get(pk=pk)
        item.delete()
        return JsonResponse({}, status=204)
    except WatchItem.DoesNotExist:
        return JsonResponse({
          "message": "آیتم موردنظر یافت نشد!"
        }, status=404)