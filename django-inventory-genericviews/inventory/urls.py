from django.urls import path
from .views import (
    ProductListAPIView,
    ProductCreateAPIView,
    ProductRetrieveAPIView,
    ProductUpdateAPIView,
    ProductDestroyAPIView,
)

app_name = "inventory"

urlpatterns = [
    path("products/", ProductListAPIView.as_view(), name="product_list"),
    path("products/create/", ProductCreateAPIView.as_view(), name="product_create"),
    path("products/<int:id>/", ProductRetrieveAPIView.as_view(), name="product_detail"),
    path("products/<int:id>/update/", ProductUpdateAPIView.as_view(), name="product_update"),
    path("products/<int:id>/delete/", ProductDestroyAPIView.as_view(), name="product_delete"),
]
