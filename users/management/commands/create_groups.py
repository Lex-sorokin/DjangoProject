from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission

class Command(BaseCommand):
    help = 'Создает группы Модератор продуктов и Контент-менеджер с нужными правами'

    def handle(self, *args, **kwargs):
        # 1. Группа "Модератор продуктов"
        moderator_group, _ = Group.objects.get_or_create(name='Модератор продуктов')
        mod_perms = Permission.objects.filter(
            codename__in=['can_unpublish_product', 'delete_product'],
            content_type__app_label='catalog'
        )
        moderator_group.permissions.set(mod_perms)
        self.stdout.write(self.style.SUCCESS('Группа "Модератор продуктов" настроена'))

        # 2. Дополнительное задание: Группа "Контент-менеджер"
        cm_group, _ = Group.objects.get_or_create(name='Контент-менеджер')
        blog_perms = Permission.objects.filter(
            content_type__app_label='blog'
        )
        cm_group.permissions.set(blog_perms)
        self.stdout.write(self.style.SUCCESS('Группа "Контент-менеджер" настроена'))
