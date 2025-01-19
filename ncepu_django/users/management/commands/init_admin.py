from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

User = get_user_model()


class Command(BaseCommand):
    help = '创建默认管理员用户'

    def handle(self, *args, **options):
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser(
                username='admin',
                password='123456',
                email='admin@example.com'
            )
            self.stdout.write(self.style.SUCCESS('成功创建管理员用户'))
        else:
            self.stdout.write(self.style.WARNING('管理员用户已存在'))
