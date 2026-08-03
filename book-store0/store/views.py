from django.shortcuts import render

from .models import Book
from django.db.models import Max


def book_list(request):
    title = request.GET.get("title")
    author = request.GET.get("author")
    min_price = request.GET.get("min_price") or 0
    max_price = request.GET.get("max_price") or Book.objects.aggregate(max=Max('price'))['max']

    books = Book.objects.all()

    if title:
        books = books.filter(title__contains=title)
    if author:
        books = books.filter(author__contains=author)

    books = books.filter(price__gte=min_price, price__lte=max_price).order_by('-price')

    context = {
        "books": books,
        "query": request.GET
    }
    return render(request, "books.html", context)
