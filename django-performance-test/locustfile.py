from locust import HttpUser, task, between


class ShopUser(HttpUser):
    wait_time = between(1, 3)

    @task(3)
    def products_list(self):
        self.client.get("/api/products/")

    @task(1)
    def create_order(self):
        self.client.post("/api/orders/",
                         json={
                             "item_name": "Keyboard",
                             "quantity": 1,
                             "unit_price": 100
                         })


