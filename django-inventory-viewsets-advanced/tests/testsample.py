from django.test import TestCase
from django.urls import reverse, NoReverseMatch
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework.viewsets import ModelViewSet, ReadOnlyModelViewSet, GenericViewSet
from rest_framework import mixins

from inventory.models import Product, Order, Note
from inventory.views import ProductViewSet, OrderViewSet, NoteViewSet


class ViewSetTypesTests(TestCase):
    def test_product_viewset_is_readonly_modelviewset(self):
        self.assertTrue(issubclass(ProductViewSet, ReadOnlyModelViewSet))

    def test_order_viewset_is_modelviewset(self):
        self.assertTrue(issubclass(OrderViewSet, ModelViewSet))

    def test_note_viewset_is_genericviewset_with_expected_mixins(self):
        self.assertTrue(issubclass(NoteViewSet, GenericViewSet))
        self.assertTrue(issubclass(NoteViewSet, mixins.ListModelMixin))
        self.assertTrue(issubclass(NoteViewSet, mixins.CreateModelMixin))
        self.assertTrue(issubclass(NoteViewSet, mixins.RetrieveModelMixin))
        self.assertFalse(issubclass(NoteViewSet, mixins.UpdateModelMixin))
        self.assertFalse(issubclass(NoteViewSet, mixins.DestroyModelMixin))


class ProductsEndpointsTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_products_list_returns_only_active_and_is_not_paginated(self):
        p1 = Product.objects.create(title="Keyboard", price=100, stock=5, is_active=True)
        Product.objects.create(title="Old Mouse", price=20, stock=0, is_active=False)
        p2 = Product.objects.create(title="Mouse", price=50, stock=10, is_active=True)

        resp = self.client.get("/api/products/")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        data = resp.json()
        self.assertIsInstance(data, list)
        self.assertEqual([x["id"] for x in data], [p2.id, p1.id])

    def test_products_search_and_ordering(self):
        Product.objects.create(title="Gaming Mouse", price=80, stock=10, is_active=True)
        Product.objects.create(title="Office Mouse", price=20, stock=10, is_active=True)
        Product.objects.create(title="Keyboard", price=30, stock=10, is_active=True)

        resp = self.client.get("/api/products/?search=mouse&ordering=price")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        data = resp.json()
        self.assertEqual([x["title"] for x in data], ["Office Mouse", "Gaming Mouse"])

    def test_products_create_is_not_allowed(self):
        resp = self.client.post("/api/products/", {"title": "X", "price": 1, "stock": 1}, format="json")
        self.assertEqual(resp.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)


class OrdersEndpointsTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_order_detail_reverse_uses_code_kwarg(self):
        order = Order.objects.create(
            product=Product.objects.create(title="A", price=10, stock=10, is_active=True),
            quantity=1,
            total_price=10,
        )
        try:
            url = reverse("order-detail", kwargs={"code": order.tracking_code})
        except NoReverseMatch:
            self.fail("order-detail URL should accept 'code' as the lookup kwarg (lookup_url_kwarg='code').")
        self.assertIn(order.tracking_code, url)

    def test_create_order_computes_total_price(self):
        product = Product.objects.create(title="Monitor", price=200, stock=10, is_active=True)
        resp = self.client.post("/api/orders/", {"product": product.id, "quantity": 3}, format="json")
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        data = resp.json()
        self.assertIn("tracking_code", data)
        self.assertEqual(data["total_price"], 600)
        self.assertEqual(data["status"], "pending")

    def test_orders_list_is_paginated_and_excludes_canceled_and_is_optimized(self):
        product = Product.objects.create(title="Item", price=10, stock=10, is_active=True)
        for _ in range(3):
            Order.objects.create(product=product, quantity=1, total_price=10, status="pending")
        canceled = Order.objects.create(product=product, quantity=1, total_price=10, status="canceled")
        for _ in range(4):
            Order.objects.create(product=product, quantity=2, total_price=20, status="shipped")

        with self.assertNumQueries(2):
            resp = self.client.get("/api/orders/")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        data = resp.json()
        self.assertIsInstance(data, dict)
        self.assertIn("results", data)
        self.assertEqual(data["count"], 7)  # 8 total - 1 canceled
        codes = [x["tracking_code"] for x in data["results"]]
        self.assertNotIn(canceled.tracking_code, codes)

    def test_orders_search_and_ordering(self):
        p1 = Product.objects.create(title="Gaming Mouse", price=80, stock=10, is_active=True)
        p2 = Product.objects.create(title="Keyboard", price=30, stock=10, is_active=True)
        o1 = Order.objects.create(product=p1, quantity=1, total_price=80, status="pending")
        o2 = Order.objects.create(product=p2, quantity=2, total_price=60, status="pending")

        resp = self.client.get("/api/orders/?search=mouse")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        data = resp.json()["results"]
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["tracking_code"], o1.tracking_code)

        resp = self.client.get("/api/orders/?ordering=total_price")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        data = resp.json()["results"]
        # first two should be the cheapest ones
        self.assertEqual([x["tracking_code"] for x in data[:2]], [o2.tracking_code, o1.tracking_code])