from django.db.models.signals import post_save, m2m_changed
from django.dispatch import receiver

from django.contrib.auth import get_user_model
from .models import Profile, Website

User = get_user_model()


@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)


@receiver(m2m_changed, sender=Website.users.through)
def update_bio(sender, instance, action, reverse, model, pk_set, **kwargs):
    if action in ("post_add", "post_remove", "post_clear"):
        if reverse:
            user = instance
            profile = Profile.objects.get(user=user)
            websites = Website.objects.filter(users=user).order_by('url')
            list_of_urls = []
            for website in websites:
                list_of_urls.append(website.url)
            bio = '\n'.join(list_of_urls)
            profile.bio = bio
            profile.save()
        else:
            website = instance
            affected_users = User.objects.filter(pk__in=pk_set)
            for user in affected_users:
                profile = Profile.objects.get(user=user)
                websites = Website.objects.filter(users=user).order_by('url')
                list_of_urls = []
                for website in websites:
                    list_of_urls.append(website.url)
                bio = '\n'.join(list_of_urls)
                profile.bio = bio
                profile.save()

    else:
        pass
