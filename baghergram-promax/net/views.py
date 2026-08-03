from django.shortcuts import render, get_object_or_404

from net.queries import (
    get_all_discussions,
    get_discussion_messages,
    get_bagher_memberships,
    get_discussions_with_messages_and_tags,
)


def discussions_list(request):
    discussions = get_all_discussions()
    return render(request, 'net/discussions_list.html', {'discussions': discussions})


def discussion_detail(request, discussion_id):
    discussion = get_object_or_404(get_all_discussions(), id=discussion_id)
    messages = get_discussion_messages(discussion_id)
    return render(request, 'net/discussion_detail.html', {
        'discussion': discussion,
        'messages': messages,
    })


def bagher_memberships(request):
    memberships = get_bagher_memberships()
    return render(request, 'net/user_memberships.html', {'memberships': memberships})


def discussions_full(request):
    discussions = get_discussions_with_messages_and_tags()
    return render(request, 'net/discussions_full.html', {'discussions': discussions})
