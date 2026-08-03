from django.db import models


class SoftDeleteManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(
            is_deleted=False
        )

    def get_deleted_objects(self):
        return super().get_queryset().filter(
            is_deleted=True
        )
