class ShippingCalculator:
    BASE = 10000
    PER_KM = 200

    def calculate(self, weight_kg: float, distance_km: float) -> int:
        if weight_kg <= 0:
            raise ValueError("weight must be positive")
        if distance_km <= 0:
            raise ValueError("distance must be positive")

        amount = self.BASE + int(distance_km * self.PER_KM) + int(weight_kg * 500)
        if distance_km > 100:
            amount += 5000
        return amount
