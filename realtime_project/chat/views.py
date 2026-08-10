from django.shortcuts import render


# def echo_test(request):
#     return render(request, "chat/echo_test.html")
#
#
# def chat_room(request, room_name):
#     return render(request, "chat/room.html", {
#         "room_name": room_name,
#     })


def index(request):
    return render(request, "chat/index.html")


def room(request, room_name):
    return render(request, "chat/room.html", {
        "room_name": room_name,
    })
