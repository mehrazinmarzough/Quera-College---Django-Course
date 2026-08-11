from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from .tasks import send_welcome_email

@csrf_exempt
def send_email_view(request):
    if request.method == 'POST':
        try:
            # TODO: Parse request body as JSON
            # TODO: Extract 'email'
            # TODO: Call send_welcome_email asynchronously
            # TODO: Return success JsonResponse
            pass
        except json.JSONDecodeError:
            pass
    
    return JsonResponse({"error": "Invalid request"}, status=400)
