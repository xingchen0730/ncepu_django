import logging
from .schedulers import scheduler_manager
from ncepu_django.utils.scan_pending_algorithms import scan_pending_algorithms
from django_apscheduler.models import DjangoJob, DjangoJobExecution

logger = logging.getLogger(__name__)


def init_jobs():
    """初始化定时任务"""
    scheduler = scheduler_manager.scheduler
    scheduler.add_job(
        scan_pending_algorithms,
        trigger='interval',
        minutes=1,
        id='scan_pending_algorithms_task',
        replace_existing=True
    )


def cleanup_jobs():
    """清理定时任务"""
    # 删除特定的任务
    DjangoJob.objects.filter(id='scan_pending_algorithms').delete()

    # 删除所有相关的执行记录
    DjangoJobExecution.objects.filter(job_id='scan_pending_algorithms').delete()
