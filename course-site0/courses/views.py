from django.shortcuts import render

from courses.models import Course


def course_detail_view(request, course_id):
    course = Course.objects.get(pk=course_id)
    return render(request, 'courses/course_detail.html', {'course': course})


def course_list_view(request):
    courses = Course.objects.all()
    ordering = request.GET.get('ordering')
    if ordering:
        if ordering == 'ASC':
            courses = courses.order_by('price')
        elif ordering == 'DESC':
            courses = courses.order_by('-price')

    return render(request, 'courses/course_list.html',{
        'courses': courses,
        'ordering': ordering
    })
