from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt

from .models import Task


@csrf_exempt
def delete_task(request, task_id):
    if request.method == 'DELETE':
        try:
            task = Task.objects.get(id=task_id)
            res = f"Task Done: '{task.name}'"
            task.delete()
            return HttpResponse(res)
        except Task.DoesNotExist:
            return HttpResponse(f"There isn't any task with id '{task_id}'")
