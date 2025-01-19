from django.core.management.base import BaseCommand
from ncepu_django.scheduler.tasks import cleanup_jobs


class Command(BaseCommand):
    help = '清理定时任务'

    def handle(self, *args, **options):
        cleanup_jobs()
        self.stdout.write(self.style.SUCCESS('成功清理定时任务'))
