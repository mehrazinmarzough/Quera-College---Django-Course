import json
import redis
from django.conf import settings
from django.http import StreamingHttpResponse, JsonResponse
from django.views.decorators.http import require_GET, require_POST
from django.views.decorators.csrf import csrf_exempt
from app.models import FileUpload
from app.tasks import process_csv_file


@require_POST
@csrf_exempt
def upload_file(request):
    uploaded = request.FILES.get("file")
    if not uploaded:
        return JsonResponse({"error": "No file provided"}, status=400)

    upload = FileUpload.objects.create(file=uploaded)
    process_csv_file.delay(upload.id)

    return JsonResponse({
        "upload_id": upload.id,
        "status": "pending",
        "stream_url": f"/processing/progress/{upload.id}/",
    })


@require_GET
def stream_progress(request, upload_id):
    try:
        FileUpload.objects.get(id=upload_id)
    except FileUpload.DoesNotExist:
        return JsonResponse({"error": "Upload not found"}, status=404)

    def event_stream():
        r = redis.Redis.from_url(settings.CELERY_BROKER_URL)
        pubsub = r.pubsub()
        channel = f"upload_progress:{upload_id}"
        pubsub.subscribe(channel)

        try:
            for message in pubsub.listen():
                if message["type"] == "message":
                    data = json.loads(message["data"])
                    yield f"data: {json.dumps(data)}\n\n"

                    if data.get("status") in ("completed", "failed"):
                        break
        finally:
            pubsub.unsubscribe(channel)
            pubsub.close()

    response = StreamingHttpResponse(
        event_stream(),
        content_type="text/event-stream",
    )
    response["Cache-Control"] = "no-cache"
    response["X-Accel-Buffering"] = "no"
    return response

def event_stream_with_id():
    message_id = 0
    r = redis.Redis.from_url(settings.CELERY_BROKER_URL)
    pubsub = r.pubsub()
    pubsub.subscribe("my_channel")

    try:
        for message in pubsub.listen():
            if message["type"] == "message":
                message_id += 1
                data = message["data"].decode()
                yield f"id: {message_id}\ndata: {data}\n\n"
    finally:
        pubsub.unsubscribe("my_channel")
        pubsub.close()


@require_GET
def sse_with_resume(request):
    last_id = request.headers.get("Last-Event-ID")

    def event_stream():
        start_from = int(last_id) if last_id else 0

        for msg_id, data in get_messages_after(start_from):
            yield f"id: {msg_id}\ndata: {json.dumps(data)}\n\n"

    response = StreamingHttpResponse(
        event_stream(),
        content_type="text/event-stream",
    )
    response["Cache-Control"] = "no-cache"
    response["X-Accel-Buffering"] = "no"
    return response
