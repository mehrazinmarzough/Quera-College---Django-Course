from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from .tasks import send_welcome_email

@csrf_exempt
def send_email_view(request):
    if request.method == 'POST':
        try:
            # TODO: Parse request body as JSON
            body = json.loads(request.body)
            # TODO: Extract 'email'
            email = body.get('email')
            # TODO: Call send_welcome_email asynchronously
            send_welcome_email.delay(email)
            # TODO: Return success JsonResponse
            return JsonResponse({
              "status": "queued",
              "email": email})

        except json.JSONDecodeError:
            pass
    
    return JsonResponse({"error": "Invalid request"}, status=400)
