from django.urls import path
from . import views

app_name = "store"

urlpatterns = [
    path("", views.landing, name="landing"),
    path("products/<int:pk>/", views.product_detail, name="product_detail"),
]
