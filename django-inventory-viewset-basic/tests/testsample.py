from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework import viewsets

from inventory.models import Order
from inventory.views import OrderViewSet


class ViewSetBasicsTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_viewset_is_viewset(self):
        self.assertTrue(issubclass(OrderViewSet, viewsets.ViewSet))

    def test_create_blank_item_name_returns_400_with_message(self):
        resp = self.client.post(
            "/api/orders/",
            {"item_name": "   ", "quantity": 2, "unit_price": 10},
            format="json",
        )
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        data = resp.json()
        self.assertIn("item_name", data)
        self.assertEqual(data["item_name"][0], "Item name cannot be blank.")

    def test_create_order_returns_201_and_computes_total_price(self):
        resp = self.client.post(
            "/api/orders/",
            {"item_name": "Keyboard", "quantity": 3, "unit_price": 100},
            format="json",
        )
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        data = resp.json()
        self.assertIn("tracking_code", data)
        self.assertEqual(data["total_price"], 300)

    def test_list_orders_returns_newest_first(self):
        o1 = Order.objects.create(item_name="A", quantity=1, unit_price=10, total_price=10)
        o2 = Order.objects.create(item_name="B", quantity=2, unit_price=20, total_price=40)
        resp = self.client.get("/api/orders/")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        data = resp.json()
        self.assertEqual(data[0]["tracking_code"], o2.tracking_code)
        self.assertEqual(data[1]["tracking_code"], o1.tracking_code)

    def test_retrieve_order_by_tracking_code(self):
        order = Order.objects.create(item_name="Mouse", quantity=2, unit_price=50, total_price=100)
        resp = self.client.get(f"/api/orders/{order.tracking_code}/")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.json()["tracking_code"], order.tracking_code)