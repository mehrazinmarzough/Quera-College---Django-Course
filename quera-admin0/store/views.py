from django.shortcuts import render, get_object_or_404
from .models import Category, Product


def landing(request):
    categories = Category.objects.order_by("name")
    products = (
        Product.objects.select_related("category", "company", "company__address")
        .order_by("name")[:12]
    )
    return render(request, "store/landing.html", {"categories": categories, "products": products})


def product_detail(request, pk: int):
    product = get_object_or_404(
        Product.objects.select_related("category", "company", "company__address"),
        pk=pk,
    )
    return render(request, "store/product_detail.html", {"product": product})
