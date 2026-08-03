from django.http import HttpResponse

from .models import Book
from .render import render_to_readable_output
from django.db.models import Max


def book_list(request):
    min_price = request.GET.get('min_price') or 0
    all_time_max_price = Book.objects.aggregate(Max('price'))['price__max']
    max_price = request.GET.get('max_price') or all_time_max_price
    author = request.GET.get('author') or ''
    name = request.GET.get('name') or ''

    all_books = Book.objects.filter(price__gte=min_price, price__lte=max_price, author__icontains=author, name__icontains=name)

    rendered_string = render_to_readable_output(all_books)
    return HttpResponse(rendered_string)
