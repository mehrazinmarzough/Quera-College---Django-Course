from django.shortcuts import render


def echo_test(request):
    return render(request, "chat/echo_test.html")
