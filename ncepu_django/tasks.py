from datetime import datetime
import logging
from apscheduler.triggers.cron import CronTrigger
from .schedulers import scheduler_manager

logger = logging.getLogger(__name__)


def my_job():
    message = f"定时任务执行: {datetime.now()}"
    logger.info(message)
    print(message)


def init_jobs():
    """初始化定时任务"""
    try:
        # 每分钟执行一次
        scheduler_manager.add_job(
            my_job,
            trigger=CronTrigger(minute="*/1"),
            id="my_job",
            max_instances=1,
            replace_existing=True,
        )
        logger.info("定时任务初始化成功")
    except Exception as e:
        logger.error(f"定时任务初始化失败: {str(e)}")
