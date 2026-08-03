from django.db import models


class Product(models.Model):
    title = models.CharField(max_length=120)
    price = models.PositiveIntegerField()
    discount_percent = models.IntegerField(default=0)

    def final_price(self):
        if self.discount_percent < 0 or self.discount_percent > 100:
            raise ValueError("discount must be between 0 and 100")
        return self.price * (100 - self.discount_percent) // 100
