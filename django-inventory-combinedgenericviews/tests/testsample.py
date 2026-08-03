from django.test import TestCase
from django.urls import reverse

from rest_framework import status
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView
from rest_framework.test import APIClient

from inventory.models import Order, Product
from inventory import views as inventory_views


class InventoryCombinedGenericViewsTests(TestCase):
    def setUp(self):
        self.client = APIClient()

        self.products_url = reverse("inventory:product_list_create")

        self.p_keyboard = Product.objects.create(title="Keyboard", price=100, stock=10)
        self.p_mouse = Product.objects.create(title="Mouse", price=50, stock=30)
        self.p_monitor = Product.objects.create(title="Monitor", price=300, stock=5)

    # ---------- Helpers ----------
    def create_order(self, *, product, quantity, status_value="pending"):
        # We create orders directly to make list/search/ordering tests easier.
        order = Order.objects.create(product=product, quantity=quantity, status=status_value, total_price=product.price * quantity)
        return order

    def assert_product_shape(self, data):
        for k in ["id", "title", "price", "stock", "created_at"]:
            self.assertIn(k, data)

    def assert_order_list_item_shape(self, data):
        for k in ["tracking_code", "product", "product_title", "quantity", "total_price", "status", "created_at"]:
            self.assertIn(k, data)

    def assert_order_detail_shape(self, data):
        for k in ["tracking_code", "product", "product_title", "product_price", "quantity", "total_price", "status", "created_at"]:
            self.assertIn(k, data)

    # ---------- Meta tests ----------
    def test_views_are_combined_generic_views(self):
        self.assertTrue(
            issubclass(inventory_views.ProductListCreateAPIView, ListCreateAPIView),
            "ProductListCreateAPIView must inherit from ListCreateAPIView.",
        )
        self.assertTrue(
            issubclass(inventory_views.ProductDetailAPIView, RetrieveUpdateDestroyAPIView),
            "ProductDetailAPIView must inherit from RetrieveUpdateDestroyAPIView.",
        )
        self.assertTrue(
            issubclass(inventory_views.OrderListCreateAPIView, ListCreateAPIView),
            "OrderListCreateAPIView must inherit from ListCreateAPIView.",
        )
        self.assertTrue(
            issubclass(inventory_views.OrderDetailAPIView, RetrieveUpdateDestroyAPIView),
            "OrderDetailAPIView must inherit from RetrieveUpdateDestroyAPIView.",
        )

    # ---------- Products CRUD ----------
    def test_products_list_returns_200_and_product_fields(self):
        Product.objects.create(title="Laptop", price=1000, stock=2)

        res = self.client.get(self.products_url)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        data = res.json()
        self.assertIsInstance(data, list)
        self.assertGreaterEqual(len(data), 1)
        self.assert_product_shape(data[0])

    def test_products_create_returns_201(self):
        payload = {"title": "USB Cable", "price": 10, "stock": 99}
        res = self.client.post(self.products_url, payload, format="json")
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        data = res.json()
        self.assert_product_shape(data)
        self.assertEqual(data["title"], "USB Cable")

    def test_product_detail_update_delete(self):
        product = Product.objects.create(title="Desk", price=200, stock=3)
        url = reverse("inventory:product_detail", kwargs={"pk": product.pk})

        # Retrieve
        res = self.client.get(url)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assert_product_shape(res.json())

        # Patch
        res = self.client.patch(url, {"stock": 7}, format="json")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.json()["stock"], 7)

        # Put (full)
        res = self.client.put(url, {"title": "Desk", "price": 250, "stock": 1}, format="json")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.json()["price"], 250)

        # Delete
        res = self.client.delete(url)
        self.assertEqual(res.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Product.objects.filter(pk=product.pk).exists())

    # ---------- Orders: list/create ----------
    def test_orders_list_is_paginated_and_excludes_canceled(self):
        # Create 7 orders so we can see pagination (page_size=5)
        o1 = self.create_order(product=self.p_keyboard, quantity=1, status_value="pending")
        o2 = self.create_order(product=self.p_mouse, quantity=2, status_value="shipped")
        o3 = self.create_order(product=self.p_monitor, quantity=1, status_value="pending")
        o4 = self.create_order(product=self.p_keyboard, quantity=3, status_value="pending")
        o5 = self.create_order(product=self.p_mouse, quantity=1, status_value="shipped")
        o6 = self.create_order(product=self.p_monitor, quantity=2, status_value="pending")
        _canceled = self.create_order(product=self.p_mouse, quantity=9, status_value="canceled")

        url = reverse("inventory:order_list_create")

        with self.assertNumQueries(2):
            res = self.client.get(url)

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        data = res.json()

        # Paginated response shape
        for k in ["count", "next", "previous", "results"]:
            self.assertIn(k, data)

        self.assertEqual(data["count"], 6)  # canceled excluded
        self.assertEqual(len(data["results"]), 5)  # page 1

        # Each item shape
        self.assert_order_list_item_shape(data["results"][0])

        # Default ordering is newest first (created_at desc)
        # Our last non-canceled order created is o6
        self.assertEqual(data["results"][0]["tracking_code"], o6.tracking_code)

    def test_orders_pagination_second_page(self):
        for i in range(7):
            self.create_order(product=self.p_keyboard, quantity=i + 1, status_value="pending")

        url = reverse("inventory:order_list_create") + "?page=2"
        res = self.client.get(url)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        data = res.json()
        self.assertEqual(data["count"], 7)
        # page_size=5 -> page2 has 2 items
        self.assertEqual(len(data["results"]), 2)

    def test_orders_search_by_tracking_code_and_product_title(self):
        a = self.create_order(product=self.p_keyboard, quantity=1, status_value="pending")
        b = self.create_order(product=self.p_mouse, quantity=1, status_value="pending")

        url = reverse("inventory:order_list_create")

        # Search by tracking_code
        res = self.client.get(url, {"search": a.tracking_code})
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        results = res.json()["results"]
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["tracking_code"], a.tracking_code)

        # Search by product title
        res = self.client.get(url, {"search": "Mouse"})
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        results = res.json()["results"]
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["tracking_code"], b.tracking_code)
