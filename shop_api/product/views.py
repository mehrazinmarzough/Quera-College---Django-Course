from rest_framework.views import APIView
from rest_framework.response import Response


from .models import Product
from .serializers import ProductSerializer


#TODO
# - import method_decorator from django.utils.decorators
# - import cache_page from django.views.decorators.cache

# - add a decorator to cache the view response for 60 seconds
# - use method_decorator with cache_page(60)
# - apply it to the class using name='dispatch'

class ProductListView(APIView):

    def get(self, request):
        products = Product.objects.all()
        serializer = ProductSerializer(products, many=True)
        return Response(serializer.data)
