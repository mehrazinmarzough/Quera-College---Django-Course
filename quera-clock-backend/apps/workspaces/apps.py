import importlib

from django.apps import AppConfig


class WorkspacesConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.workspaces"
    label = "workspaces"

    def ready(self):
        importlib.import_module(f"{self.name}.signals")
