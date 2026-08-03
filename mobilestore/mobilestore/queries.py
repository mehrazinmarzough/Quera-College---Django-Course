from .models import Brand, Mobile


def list_all_brands():      # not
    query = Brand.objects.all()
    return query


def list_all_mobiles():     # not
    query = Mobile.objects.all()
    return query


def price_of_mobile_with_model(model):
    mobile = Mobile.objects.get(model=model)
    return mobile.price


def most_expensive_mobile():    # not
    query = Mobile.objects.order_by('-price').first()
    return query


def all_mobiles_with_brand_of(brand_name):
    query = Mobile.objects.filter(brand__name__exact=brand_name)
    return query


def all_available_mobiles_with_price_in_range(min_price, max_price):
    query = Mobile.objects.filter(price__gte=min_price, is_available=True, price__lte=max_price).count()
    return query
