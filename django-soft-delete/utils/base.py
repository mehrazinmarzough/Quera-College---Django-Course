from django.db import models
from django.utils import timezone

from utils.managers import SoftDeleteManager


class SoftDeleteBaseModel(models.Model):
    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = SoftDeleteManager()
    all_objects = models.Manager()

    class Meta:
        abstract = True

    def delete(self, using=None, keep_parents=False):
        """
        Delete function for soft deleting a model object instance.
        """
        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.save()

    def restore(self, *args, **kwargs):
        """
        Restore function for recovering a model object instance.
        """
        self.is_deleted = False
        self.deleted_at = None
        self.save()

    def permanent_delete(self, *args, **kwargs):
        """
        function for permanently delete object instance.
        """
        super().delete()
