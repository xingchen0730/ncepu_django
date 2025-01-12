import os
import django


def create_admin():
    # 确保在函数内部设置环境变量
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ncepu_django.settings')
    django.setup()

    from django.contrib.auth import get_user_model
    User = get_user_model()

    if not User.objects.filter(username='admin').exists():
        User.objects.create_superuser(
            username='admin',
            password='123456',
            email='admin@example.com',
            mobile='13800138000'
        )
        print("Admin user created successfully!")
    else:
        print("Admin user already exists!")


if __name__ == '__main__':
    create_admin()
