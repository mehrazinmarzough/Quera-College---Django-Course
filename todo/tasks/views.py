from django.http import HttpResponse

from tasks.models import Task


def list_create_tasks(request):
    if request.method == 'GET':
        query = Task.objects.order_by('name').values_list('name', flat=True)
        print(query)
        return HttpResponse('<br>'.join(query))


def count_tasks(request):
    if request.method == 'GET':
        count = Task.objects.all().count()

        return HttpResponse(f"You have '{count}' tasks to do")
