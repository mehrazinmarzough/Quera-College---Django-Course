from django.db.models import Q, F, Count, Avg, Min

from store.models import Mobile, Brand


def filtered_mobiles_query():
    query = Mobile.objects.filter(~Q(brand__nationality='China') & (Q(price__gt=10000000) | (Q(display_size__gt=6) & Q(is_available=False))))
    return query


def mobiles_with_diff_origin_and_cheap():
    query = Mobile.objects.filter(~Q(brand__nationality=F('made_in')) | Q(price__lte=5000000))
    return query


def brands_with_available_or_affordable_mobiles():
    query = Brand.objects.annotate(mobile_count=Count('mobile__model'), avg_price=Avg('mobile__price')).filter(Q(mobile_count__gte=2) | Q(avg_price__gte=10_000_000))
    return query


def expensive_mobiles_for_brands(brands=None, min_price=None):
    if not brands:
        brands = []
    if not min_price:
        min_price = 0
    query = Mobile.objects.filter(Q(brand__name__in=brands) | Q(price__gte=min_price))
    return query
