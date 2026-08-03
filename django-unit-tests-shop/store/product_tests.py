from django.test import TestCase

from store.models import Product


class ProductUnitTests(TestCase):
    def test_valid_input(self):
        p1 = Product.objects.create(title="test1", price=1000, discount_percent=0)
        p2 = Product.objects.create(title="test2", price=1000, discount_percent=10)
        p3 = Product.objects.create(title="test1", price=1000, discount_percent=99)
        p4 = Product.objects.create(title="test1", price=1000, discount_percent=100)
        fp1 = p1.final_price()
        fp2 = p2.final_price()
        fp3 = p3.final_price()
        fp4 = p4.final_price()

        self.assertEqual(fp1, 1000)
        self.assertEqual(fp2, 900)
        self.assertEqual(fp3, 10)
        self.assertEqual(fp4, 0)

    def test_invalid_discount_percent(self):
        p1 = Product.objects.create(title="test1", price=1000, discount_percent=101)
        p2 = Product.objects.create(title="test2", price=1000, discount_percent=-1)

        with self.assertRaisesMessage(ValueError, "discount must be between 0 and 100"):
            p1.final_price()
        with self.assertRaisesMessage(ValueError, "discount must be between 0 and 100"):
            p2.final_price()


