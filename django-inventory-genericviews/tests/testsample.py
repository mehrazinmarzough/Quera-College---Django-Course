from django.test import TestCase
from django.urls import reverse

from rest_framework.test import APIClient
from rest_framework import status
from rest_framework.generics import (
    ListAPIView,
    CreateAPIView,
    RetrieveAPIView,
    UpdateAPIView,
    DestroyAPIView,
)

from inventory.models import Product
from inventory import views as inventory_views


class InventoryGenericViewsBasicTests(TestCase):
    def setUp(self):
        self.client = APIClient()

        self.list_url = reverse("inventory:product_list")
        self.create_url = reverse("inventory:product_create")

        self.p1 = Product.objects.create(title="Keyboard", price=100, stock=10)
        self.p2 = Product.objects.create(title="Mouse", price=50, stock=30)

    def assert_product_shape(self, obj):
        for key in ["id", "title", "price", "stock", "created_at"]:
            self.assertIn(key, obj)

    def test_views_are_generic_views(self):
        self.assertTrue(
            issubclass(inventory_views.ProductListAPIView, ListAPIView),
            "ProductListAPIView must inherit from ListAPIView.",
        )
        self.assertTrue(
            issubclass(inventory_views.ProductCreateAPIView, CreateAPIView),
            "ProductCreateAPIView must inherit from CreateAPIView.",
        )
        self.assertTrue(
            issubclass(inventory_views.ProductRetrieveAPIView, RetrieveAPIView),
            "ProductRetrieveAPIView must inherit from RetrieveAPIView.",
        )
        self.assertTrue(
            issubclass(inventory_views.ProductUpdateAPIView, UpdateAPIView),
            "ProductUpdateAPIView must inherit from UpdateAPIView.",
        )
        self.assertTrue(
            issubclass(inventory_views.ProductDestroyAPIView, DestroyAPIView),
            "ProductDestroyAPIView must inherit from DestroyAPIView.",
        )

    def test_get_products_list_returns_200_and_product_fields(self):
        resp = self.client.get(self.list_url)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        data = resp.json()
        self.assertIsInstance(data, list)
        self.assertGreaterEqual(len(data), 2)
        self.assert_product_shape(data[0])

    def test_post_products_creates_product_returns_201(self):
        payload = {"title": "Headphones", "price": 200, "stock": 5}
        resp = self.client.post(self.create_url, payload, format="json")
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        data = resp.json()
        self.assert_product_shape(data)
        self.assertTrue(Product.objects.filter(title="Headphones").exists())