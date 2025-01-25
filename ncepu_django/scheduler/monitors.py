from apscheduler.events import (
    EVENT_JOB_EXECUTED, EVENT_JOB_ERROR,
    EVENT_JOB_ADDED, EVENT_JOB_REMOVED, EVENT_JOB_MODIFIED
)
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
import logging

logger = logging.getLogger(__name__)


class JobEventListener:
    def __init__(self, scheduler):
        self.scheduler = scheduler
        self.channel_layer = get_channel_layer()
        self.register_listeners()

    def register_listeners(self):
        """注册事件监听器"""
        self.scheduler.add_listener(self.job_event_listener,
                                    EVENT_JOB_EXECUTED |
                                    EVENT_JOB_ERROR |
                                    EVENT_JOB_ADDED |
                                    EVENT_JOB_REMOVED |
                                    EVENT_JOB_MODIFIED
                                    )

    def job_event_listener(self, event):
        """任务事件监听器"""
        try:
            event_mapping = {
                EVENT_JOB_EXECUTED: ('completed', '执行完成'),
                EVENT_JOB_ERROR: ('failed', '执行失败'),
                EVENT_JOB_ADDED: ('added', '已添加'),
                EVENT_JOB_REMOVED: ('removed', '已移除'),
                EVENT_JOB_MODIFIED: ('modified', '已修改')
            }

            status, message = event_mapping.get(event.code, (None, None))
            if status:
                # 发送WebSocket消息
                self.send_job_update(event.job_id, status, message)
                logger.info(f"任务 {event.job_id} {message}")

        except Exception as e:
            logger.error(f"处理任务事件失败: {str(e)}")

    def send_job_update(self, job_id, status, message):
        """发送任务更新消息"""
        try:
            async_to_sync(self.channel_layer.group_send)(
                "scheduler",
                {
                    "type": "job_update",
                    "message": {
                        "job_id": job_id,
                        "status": status,
                        "message": message
                    }
                }
            )
        except Exception as e:
            logger.error(f"发送WebSocket消息失败: {str(e)}")
