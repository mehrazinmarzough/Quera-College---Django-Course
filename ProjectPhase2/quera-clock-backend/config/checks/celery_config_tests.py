from django.conf import settings
from django.test import SimpleTestCase


class CeleryConfigChecks(SimpleTestCase):
    def test_celery_app_imports(self):
        from config.celery import app

        self.assertIsNotNone(app)

    def test_config_exports_celery_app(self):
        import config

        self.assertTrue(hasattr(config, "celery_app"))

    def test_broker_url_uses_redis(self):
        self.assertTrue(settings.CELERY_BROKER_URL.startswith("redis://localhost:6379/0"))

    def test_result_backend_uses_redis(self):
        self.assertTrue(settings.CELERY_RESULT_BACKEND.startswith("redis://localhost:6379/1"))

    def test_development_settings_run_tasks_eagerly(self):
        self.assertTrue(settings.CELERY_TASK_ALWAYS_EAGER)
        self.assertTrue(settings.CELERY_TASK_EAGER_PROPAGATES)