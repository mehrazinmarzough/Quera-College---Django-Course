from django.test import TestCase

from store.models import Mobile
from store import queries

class TestTasks(TestCase):
    fixtures = ('store.json', )

    def test_mobiles_with_diff_origin_and_cheap(self):
        answer = queries.mobiles_with_diff_origin_and_cheap()
        expected = Mobile.objects.filter(id__in=[1, 2, 5, 8, 9, 10, 11, 14])
        self.assertQuerySetEqual(answer, expected, ordered=False)

    def test_expensive_mobiles_for_brands_without_parameters(self):
        answer = queries.expensive_mobiles_for_brands()
        expected = Mobile.objects.all()
        self.assertQuerySetEqual(answer, expected, ordered=False)
