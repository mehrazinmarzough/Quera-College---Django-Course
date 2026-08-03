from django.urls import path

from .views import create_order, products_list

urlpatterns = [
    path('api/products/', products_list, name='products-list'),
    path('api/orders/', create_order, name='create-order'),
]
