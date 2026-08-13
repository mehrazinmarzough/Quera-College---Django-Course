from django.test import TestCase
from django.urls import reverse
from product.models import Product


# Shared dataset for all tests
PRODUCT_LIST = [
    {
        "name": "Phone X",
        "brand": "BrandA",
        "category": "phone",
        "price": "500.00",
        "is_active": True,
    },
    {
        "name": "Phone Y",
        "brand": "BrandB",
        "category": "phone",
        "price": "450.00",
        "is_active": True,
    },
    {
        "name": "Laptop Pro",
        "brand": "BrandA",
        "category": "laptop",
        "price": "1500.00",
        "is_active": True,
    },
    {
        "name": "Old Laptop",
        "brand": "BrandC",
        "category": "laptop",
        "price": "300.00",
        "is_active": False,
    },
]


class BaseProductTest(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.url = reverse("list-product")

        # Create products defined in PRODUCT_LIST
        for product in PRODUCT_LIST:
            Product.objects.create(**product)

    def _names_in_response_order(self, response):
        data = response.json()
        return [item["name"] for item in data]


class ProductListViewFilterTest(BaseProductTest):

    def test_filter_by_single_category(self):
        # ?categories=phone -> should return only phone products
        response = self.client.get(self.url, {"categories": "phone"})
        self.assertEqual(response.status_code, 200)

        data = response.json()
        self.assertEqual(len(data), 2)

        categories = {item["category"] for item in data}
        self.assertEqual(categories, {"phone"})


class ProductListViewSearchTest(BaseProductTest):

    def test_search_by_name(self):
        # ?search=Phone -> should match Phone X and Phone Y
        response = self.client.get(self.url, {"search": "Phone"})
        self.assertEqual(response.status_code, 200)

        data = response.json()
        names = {item["name"] for item in data}
        self.assertEqual(names, {"Phone X", "Phone Y"})


class ProductListViewOrderingTest(BaseProductTest):

    def test_default_ordering_is_by_name(self):
        # No ordering parameter -> should use default ordering ["name"]
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

        names = self._names_in_response_order(response)
        self.assertEqual(names, ["Laptop Pro", "Old Laptop", "Phone X", "Phone Y"])
