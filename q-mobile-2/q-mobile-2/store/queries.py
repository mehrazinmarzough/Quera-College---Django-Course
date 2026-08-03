from django.db.models import Sum, Avg, Count, Min, Max
from store.models import Mobile, Brand


def total_value_of_products():
    query = Mobile.objects.aggregate(total_value=Sum('price'))
    return query


def total_value_by_brand_name(brand_name):
    query = Mobile.objects.filter(brand__name=brand_name).aggregate(total_value=Sum('price'))
    return query


def extreme_prices_by_nationality(nationality):
    query = Mobile.objects.filter(brand__nationality=nationality).aggregate(cheap=Min('price'), expensive=Max('price'))
    return query


def avg_display_size_of_available_mobiles_in_price_range(min_price, max_price):
    query = Mobile.objects.filter(price__lte=max_price, price__gte=min_price, is_available=True).aggregate(avg=Avg('display_size'))
    return query


def available_count_per_brand():
    query = Brand.objects.filter(mobile__is_available=True).annotate(available_count=Count('mobile')).values('name', 'available_count')
    return query


def avg_price_per_brand():
    query = Brand.objects.filter(mobile__is_available=True).annotate(avg_price=Avg('mobile__price')).values("name", "avg_price").order_by('-avg_price')
    return query
