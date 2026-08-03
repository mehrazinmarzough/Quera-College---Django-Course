from django.http import HttpResponse


def happy_msg(request, name, times):
    response = ""
    if times >= 0:
        for i in range(times):
            response += f"You are great, {name} :)<br>"

        return HttpResponse(response)


def sad_msg(request, name):
    response = f"Nobody likes you, {name}!"
    return HttpResponse(response)