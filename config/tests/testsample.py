from django.test import TestCase

from mobilestore import queries
from mobilestore.models import Brand


class TestTasks(TestCase):
    fixtures = ('store',)

    def test_all_brands_not_in_korea_china(self):
        solution = Brand.objects.filter(id__in=[4])
        answer = queries.all_brands_not_in_korea_china()
        self.assertQuerySetEqual(
            solution, answer, ordered=False, transform=lambda x: x
        )
