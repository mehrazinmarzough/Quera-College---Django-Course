from django.db import models


class FileUpload(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "در انتظار"
        PROCESSING = "processing", "در حال پردازش"
        COMPLETED = "completed", "تکمیل شده"
        FAILED = "failed", "ناموفق"

    file = models.FileField(upload_to="uploads/")
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )
    total_rows = models.IntegerField(default=0)
    processed_rows = models.IntegerField(default=0)
    result_summary = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Upload #{self.pk} — {self.status}"
