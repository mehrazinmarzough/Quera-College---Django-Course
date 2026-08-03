from django.urls import path

from . import views

app_name = "inventory"

urlpatterns = [
    # Products
    path("products/", views.ProductListCreateAPIView.as_view(), name="product_list_create"),
    path("products/<int:pk>/", views.ProductDetailAPIView.as_view(), name="product_detail"),

    # Orders
    path("orders/", views.OrderListCreateAPIView.as_view(), name="order_list_create"),
    path("orders/<str:code>/", views.OrderDetailAPIView.as_view(), name="order_detail"),
]
