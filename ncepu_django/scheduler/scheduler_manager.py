from apscheduler.schedulers.background import BackgroundScheduler
from django_apscheduler.jobstores import DjangoJobStore
from django.conf import settings
from .monitors import JobEventListener
import logging
import atexit

logger = logging.getLogger(__name__)


class SchedulerManager:
    _instance = None
    _scheduler = None
    _initialized = False
    _listener = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not self._initialized:
            self._scheduler = BackgroundScheduler(settings.SCHEDULER_CONFIG)
            self._initialized = True
            # 注册退出时的清理函数
            atexit.register(self.shutdown)

    def start(self):
        """启动调度器"""
        try:
            if not self._scheduler.running:
                # 确保只添加一次 jobstore
                if 'default' not in self._scheduler._jobstores:
                    self._scheduler.add_jobstore(DjangoJobStore(), 'default')
                if not self._listener:
                    self._listener = JobEventListener(self._scheduler)
                self._scheduler.start()
                logger.info("调度器启动成功")
        except Exception as e:
            logger.error(f"调度器启动失败: {str(e)}")

    def shutdown(self):
        """关闭调度器"""
        if self._scheduler and self._scheduler.running:
            self._scheduler.shutdown()
            logger.info("调度器已关闭")

    def add_job(self, *args, **kwargs):
        """添加任务"""
        return self._scheduler.add_job(*args, **kwargs)

    @property
    def scheduler(self):
        """获取调度器实例"""
        return self._scheduler


# 创建全局调度器管理器实例
scheduler_manager = SchedulerManager()
