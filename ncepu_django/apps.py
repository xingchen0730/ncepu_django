from django.apps import AppConfig
import os


class NcepuDjangoConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'ncepu_django'

    def ready(self):
        if os.environ.get('RUN_MAIN', None) != 'true':
            from ncepu_django.scheduler.init_tasks import init_tasks
            from ncepu_django.scheduler.scheduler_manager import scheduler_manager
            # 初始化定时任务
            init_tasks()
            # 启动调度器
            scheduler_manager.start()
