import json
import time
import random
import math

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

PRODUCTS = [
    {'id': 1, 'name': 'Keyboard', 'price': 100},
    {'id': 2, 'name': 'Mouse', 'price': 50},
    {'id': 3, 'name': 'Monitor', 'price': 300},
]


def simulate_cpu_load(iterations=100_000):
    """Simulates a CPU-heavy task like complex serialization or math."""
    x = 0
    for i in range(iterations):
        x += math.sqrt(i)
    return x


def products_list(request):
    if request.method != 'GET':
        return JsonResponse({'detail': 'method not allowed'}, status=405)

    # 1. Simulate Database Latency (I/O bound) - between 100ms and 500ms
    time.sleep(random.uniform(0.1, 0.5))

    # 2. Simulate CPU heavy processing
    simulate_cpu_load(50_000)

    # 3. Simulate random server failure (5% chance)
    if random.random() < 0.05:
        return JsonResponse({'detail': 'Database connection timeout'}, status=503)

    return JsonResponse({
        'count': len(PRODUCTS),
        'results': PRODUCTS,
    })


@csrf_exempt
def create_order(request):
    if request.method != 'POST':
        return JsonResponse({'detail': 'method not allowed'}, status=405)

    # 1. Simulate External API / Payment Gateway delay (Heavier I/O)
    time.sleep(random.uniform(0.5, 1.5))

    # 2. Simulate external API failure (10% chance)
    if random.random() < 0.10:
        return JsonResponse({'detail': 'Payment Gateway Unavailable'}, status=502)

    try:
        payload = json.loads(request.body.decode('utf-8') or '{}')
    except json.JSONDecodeError:
        return JsonResponse({'detail': 'invalid json'}, status=400)

    required_fields = {'item_name', 'quantity', 'unit_price'}
    if not required_fields.issubset(payload):
        return JsonResponse({'detail': 'invalid payload'}, status=400)

    # Simulate heavy transaction processing
    simulate_cpu_load(150_000)

    total_price = int(payload['quantity']) * int(payload['unit_price'])
    
    # 3. Simulate a rare race condition or validation error under load (2% chance)
    if random.random() < 0.02:
        return JsonResponse({'detail': 'Inventory lock failed'}, status=409)

    return JsonResponse(
        {
            'status': 'created',
            'item_name': payload['item_name'],
            'total_price': total_price,
        },
        status=201,
    )
