from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase, APIClient

from orders.models import Order


class CheckoutIntegrationTests(APITestCase):

    @patch("orders.views.charge_payment")
    def test_successful_payment(self, mock_charge):
        url = reverse("checkout")

        mock_charge.return_value = {"status": "ok", "ref_id": "REF-123"}
        data = {
            "item_name": "moz",
            "quantity": 4,
            "unit_price": 10_000,
            "card_token": "TEST_TOKEN"
        }

        response = self.client.post(url, data, format="json")

        order = Order.objects.first()

        mock_charge.assert_called_once_with(40000, data["card_token"])
        self.assertEqual(order.status, "paid")
        self.assertEqual(response.json()["status"], "paid")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    @patch("orders.views.charge_payment")
    def test_filed_payment(self, mock_charge):
        url = reverse("checkout")

        mock_charge.side_effect = RuntimeError("gateway down")
        data = {
            "item_name": "moz",
            "quantity": 4,
            "unit_price": 10_000,
            "card_token": "TEST_TOKEN"
        }

        response = self.client.post(url, data, format="json")

        order = Order.objects.first()

        mock_charge.assert_called_once_with(40000, data["card_token"])
        self.assertEqual(order.status, "failed")
        self.assertEqual(response.json()["status"], "failed")
        self.assertEqual(response.status_code, status.HTTP_502_BAD_GATEWAY)
