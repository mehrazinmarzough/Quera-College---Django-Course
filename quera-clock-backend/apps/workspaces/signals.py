from django.db import IntegrityError, transaction
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Workspace, WorkspaceMembership


@receiver(post_save, sender=Workspace)
def ensure_owner_membership(sender, instance, created, raw=False, **kwargs):
    """
    هنگام ساخت Workspace جدید، اطمینان می‌دهیم که مالک یک عضویت فعال با نقش OWNER دارد.
    - این سیگنال فقط زمانی اجرا می‌شود که رکورد جدید ساخته شده باشد (created=True).
    - اگر رکورد قبلاً به‌صورت حذف‌شده وجود داشته باشد، آن را بازیابی (restore) می‌کنیم.
    - برای جلوگیری از مشکل هنگام بارگذاری fixtures، وقتی raw=True است نادیده می‌گیریم.
    """
    if raw:
        return

    if not created:     # False means editing
        return

    # تلاش اتمیک برای جلوگیری از شرایط مسابقه؛ اگر تکراری ایجاد شد آن را هندل می‌کنیم.
    try:
        with transaction.atomic():
            # استفاده از all_objects تا اگر قبلاً عضویتی (حتی حذف‌شده) وجود داشت آن را بیابیم
            membership, created_member = WorkspaceMembership.all_objects.get_or_create(
                workspace=instance,
                user=instance.owner,
                defaults={
                    "role": WorkspaceMembership.Role.OWNER,
                    "is_active": True,
                },
            )

            if not created_member:
                # اگر رکورد وجود داشت و حذف شده بود، آن را بازیابی می‌کنیم
                if getattr(membership, "is_deleted", False):
                    membership.restore()

                # مطمئن می‌شویم نقش و وضعیت فعال بودن صحیح باشد
                changed = False
                if membership.role != WorkspaceMembership.Role.OWNER:
                    membership.role = WorkspaceMembership.Role.OWNER
                    changed = True
                if not membership.is_active:
                    membership.is_active = True
                    changed = True
                if changed:
                    membership.save()
    except IntegrityError:
        # در صورت بروز خطای یکپارچگی، تلاش می‌کنیم رکورد نهایی را بخوانیم و اصلاح کنیم
        try:
            membership = WorkspaceMembership.all_objects.filter(workspace=instance, user=instance.owner).first()
            if membership:
                if getattr(membership, "is_deleted", False):
                    membership.restore()
                if membership.role != WorkspaceMembership.Role.OWNER or not membership.is_active:
                    membership.role = WorkspaceMembership.Role.OWNER
                    membership.is_active = True
                    membership.save()
        except Exception:
            # در حالت نادر دیگر، از صدا زدن خطا صرف‌نظر می‌کنیم تا کل درخواست خراب نشود.
            pass
