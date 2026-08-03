from django.shortcuts import get_object_or_404, render, redirect

from gym.forms import CourseForm, EnrollmentForm
from gym.models import Course, Enrollment
from django.views.decorators.http import require_http_methods
from django.urls import reverse


def home(request):
    courses = Course.objects.all()
    return render(request, 'gym/home.html', {'courses': courses})


def enrollment_list(request, course_id=None):
    course = get_object_or_404(Course, pk=course_id)
    enrollments = Enrollment.objects.filter(course=course)
    context = {'enrollments': enrollments, 'course': course}
    return render(request, 'gym/enrollment_list.html', context)


@require_http_methods(['POST', 'GET'])
def create_course(request):
    if request.method == 'GET':
        form = CourseForm()
        return render(request, 'gym/create_course.html', {'form': form})
    else:
        form = CourseForm(request.POST)
        if form.is_valid():
            form.save()
            url = reverse('home')
            return redirect(url)
        else:
            return render(request, 'gym/create_course.html', {'form': form})


@require_http_methods(['GET', 'POST'])
def enroll(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    if request.method == 'GET':
        form = EnrollmentForm(course=course)
        return render(request, 'gym/enroll.html',
                      context={'form': form,
                               'course': course})
    else:
        form = EnrollmentForm(request.POST, course=course)
        if form.is_valid():
            enrollment = form.save(commit=False)
            enrollment.course = course
            enrollment.save()

            url = reverse('home')
            return redirect(url)
        else:
            return render(request, 'gym/enroll.html', {'form': form})

