from django.test import TestCase
from django.conf import settings


class CacheSettingsTest(TestCase):

    def test_cache_backend_configuration(self):
        self.assertIn("default", settings.CACHES)

        cache_config = settings.CACHES["default"]

        self.assertEqual(
            cache_config["BACKEND"],
            "django.core.cache.backends.filebased.FileBasedCache"
        )

        self.assertIn("LOCATION", cache_config)


class ThrottleSettingsTest(TestCase):

    def setUp(self):
        self.rf_settings = settings.REST_FRAMEWORK

    def test_default_throttle_classes(self):
        throttle_classes = self.rf_settings.get("DEFAULT_THROTTLE_CLASSES", [])

        self.assertIn(
            "rest_framework.throttling.UserRateThrottle",
            throttle_classes
        )

        self.assertIn(
            "rest_framework.throttling.AnonRateThrottle",
            throttle_classes
        )

    def test_default_throttle_rates(self):
        throttle_rates = self.rf_settings.get("DEFAULT_THROTTLE_RATES", {})

        self.assertEqual(throttle_rates.get("user"), "70/hour")
        self.assertEqual(throttle_rates.get("anon"), "7/hour")