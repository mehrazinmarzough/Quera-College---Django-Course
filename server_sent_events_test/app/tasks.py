import csv
import time
import json
import redis
from celery import shared_task
from django.conf import settings

redis_client = redis.Redis.from_url(settings.CELERY_BROKER_URL)


def publish_progress(upload_id, data):
    """پیشرفت را در یک کانال Redis منتشر می‌کند."""
    channel = f"upload_progress:{upload_id}"
    redis_client.publish(channel, json.dumps(data))


@shared_task(bind=True)
def process_csv_file(self, upload_id):
    from processing.models import FileUpload

    upload = FileUpload.objects.get(id=upload_id)
    upload.status = FileUpload.Status.PROCESSING
    upload.save(update_fields=["status"])

    try:
        with open(upload.file.path, "r", encoding="utf-8") as f:
            reader = list(csv.DictReader(f))

        total = len(reader)
        upload.total_rows = total
        upload.save(update_fields=["total_rows"])

        publish_progress(upload_id, {
            "status": "processing",
            "processed": 0,
            "total": total,
            "percent": 0,
        })

        processed = 0
        for i, row in enumerate(reader, start=1):
            time.sleep(0.1)
            processed += 1

            if i % 10 == 0 or i == total:
                percent = int((i / total) * 100)
                upload.processed_rows = processed
                upload.save(update_fields=["processed_rows"])

                publish_progress(upload_id, {
                    "status": "processing",
                    "processed": processed,
                    "total": total,
                    "percent": percent,
                })

        upload.status = FileUpload.Status.COMPLETED
        upload.processed_rows = processed
        upload.result_summary = f"{processed} row(s) processed successfully"
        upload.save(update_fields=["status", "processed_rows", "result_summary"])

        publish_progress(upload_id, {
            "status": "completed",
            "processed": processed,
            "total": total,
            "percent": 100,
            "summary": upload.result_summary,
        })

    except Exception as exc:
        upload.status = FileUpload.Status.FAILED
        upload.result_summary = str(exc)
        upload.save(update_fields=["status", "result_summary"])

        publish_progress(upload_id, {
            "status": "failed",
            "error": str(exc),
        })
        raise
