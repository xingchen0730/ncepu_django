import logging
from .scheduler_manager import scheduler_manager
from .task.scan_pending_algorithms import scan_pending_algorithms

logger = logging.getLogger(__name__)


def init_tasks():
    """初始化定时任务"""
    scheduler = scheduler_manager.scheduler
    scheduler.add_job(
        scan_pending_algorithms,
        trigger='interval',
        minutes=1,
        id='scan_pending_algorithms_task',
        replace_existing=True
    )
