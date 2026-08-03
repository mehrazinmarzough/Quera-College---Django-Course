from django.test import TestCase

from .services import ShippingCalculator


class ShippingUnitTests(TestCase):

    def test_valid_weight_valid_distance(self):
        calculator = ShippingCalculator()

        c1 = calculator.calculate(weight_kg=10, distance_km=10)
        c2 = calculator.calculate(weight_kg=1, distance_km=1)
        c3 = calculator.calculate(weight_kg=1, distance_km=10)
        c4 = calculator.calculate(weight_kg=10, distance_km=1)
        self.assertEqual(c1, 17_000)
        self.assertEqual(c2, 10_700)
        self.assertEqual(c3, 12_500)
        self.assertEqual(c4, 15_200)

    def test_invalid_weight_or_distance(self):
        calculator = ShippingCalculator()

        with self.assertRaisesMessage(ValueError, "weight must be positive"):
            calculator.calculate(weight_kg=-1, distance_km=10)

        with self.assertRaisesMessage(ValueError, "distance must be positive"):
            calculator.calculate(weight_kg=10, distance_km=-1)

        with self.assertRaisesMessage(ValueError, "weight must be positive"):
            calculator.calculate(weight_kg=0, distance_km=1)

        with self.assertRaisesMessage(ValueError, "distance must be positive"):
            calculator.calculate(weight_kg=1, distance_km=0)

    def test_lengthy_distance(self):
        calculator = ShippingCalculator()

        c1 = calculator.calculate(weight_kg=10, distance_km=100)
        c2 = calculator.calculate(weight_kg=10, distance_km=200)
        self.assertEqual(c1, 35_000)
        self.assertEqual(c2, 60_000)
