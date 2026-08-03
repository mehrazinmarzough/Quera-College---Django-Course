from net.models import Discussion, Message, Membership
from django.contrib.auth import get_user_model
from django.db.models import Prefetch

User = get_user_model()


def get_all_discussions():
    query = Discussion.objects.prefetch_related('tags', 'users')
    return query


def get_discussion_messages(discussion_id):
    query = Message.objects.select_related('author_id','reply_to').filter(discussion_id=discussion_id)
    return query


def get_bagher_memberships():
    query = Membership.objects.filter(user_id=1).select_related('discussion').prefetch_related('discussion__users')
    return query


def get_discussions_with_messages_and_tags():
    msg_qs = Message.objects.select_related('author','reply_to')
    prefetched_query = Prefetch('messages', msg_qs, to_attr='prefetched_messages')
    query = Discussion.objects.prefetch_related('tags', 'users', prefetched_query)
    return query
