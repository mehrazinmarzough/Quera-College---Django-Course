from django.utils.timezone import now

from django.contrib.auth import get_user_model
from django.db import models

User = get_user_model()


class Tag(models.Model):
    title = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"#{self.title}"


class Discussion(models.Model):
    tags = models.ManyToManyField(Tag, related_name='discussions')
    users = models.ManyToManyField(User, related_name='discussions', through='Membership')
    topic = models.CharField(max_length=255)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.topic}"


class Message(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='messages')
    discussion = models.ForeignKey(Discussion, on_delete=models.CASCADE, related_name='messages')
    reply_to = models.ForeignKey('self', null=True, on_delete=models.SET_NULL)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Comment on \"{self.discussion}\""


class Membership(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='memberships')
    discussion = models.ForeignKey(Discussion, on_delete=models.CASCADE, related_name='memberships')
    joined_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user} joined {self.discussion} on {self.joined_at}"
