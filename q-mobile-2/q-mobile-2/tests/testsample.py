from django.test import TestCase

from store import queries

class TestTasks(TestCase):
    fixtures = ('store.json', )

    def test_total_value_by_existing_brand_name(self):
        answer = queries.total_value_by_brand_name('Apple')
        self.assertEqual(200000000, answer['total_value'])

    def test_total_value_by_non_existing_brand_name(self):
        answer = queries.total_value_by_brand_name('NonExistentBrand')
        self.assertEqual(None, answer['total_value'])

    def test_total_value_of_products(self):
        answer = queries.total_value_of_products()
        self.assertEqual(559000000, answer['total_value'])
