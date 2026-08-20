from django.db.models.signals import post_save, m2m_changed
from django.dispatch import receiver

from django.contrib.auth import get_user_model
from .models import Profile, Website

User = get_user_model()


@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    #TODO
        # This signal runs every time a User is saved.
        # Check if the user was JUST CREATED (use the `created` flag).
        # If it is a new user, automatically create a Profile object
    pass


@receiver(m2m_changed, sender=Website.users.through)
def update_bio(sender, instance, action, reverse, model, pk_set, **kwargs):
    # This signal runs when the ManyToMany relation between
    # Website and User changes.

    #TODO
        # Step 1:
        # Ignore other actions and handle only:
        # 'post_add', 'post_remove', 'post_clear'.

        # Step 2:
        # If `reverse` is True, the change was triggered from the User side.
        # - `instance` will be the User.
        # - Get all websites related to this user.
        # - Order them by URL.
        # - Join their URLs with newline characters.
        # - Save the result into user.profile.bio.

        # Step 3:
        # If `reverse` is False, the change was triggered from the Website side.
        # - `instance` will be the Website.
        # - `pk_set` contains IDs of affected users.
        # - Fetch those users.
        # - For each user, rebuild the bio from their websites (same logic as above).
        # - Save the updated bio to user.profile.bio.
    pass