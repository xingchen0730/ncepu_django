import logging
from .schedulers import scheduler_manager
from django.conf import settings
from .utils.algorithm_parser import scan_algorithms

logger = logging.getLogger(__name__)


def scan_algorithm_task():
    """扫描算法目录的定时任务"""
    algorithm_path = settings.ALGORITHM_PATH
    scan_algorithms(algorithm_path)


def init_jobs():
    """初始化定时任务"""
    scheduler = scheduler_manager.scheduler
    
    # 添加算法扫描任务，每10分钟执行一次
    scheduler.add_job(
        scan_algorithm_task,
        trigger='interval',
        minutes=1,
        id='scan_algorithm_task',
        replace_existing=True
    )
