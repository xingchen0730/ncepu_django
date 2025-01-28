from channels.generic.websocket import AsyncWebsocketConsumer
import json

SCHEDULER_GROUP = "scheduler"


class SchedulerConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.channel_layer.group_add(SCHEDULER_GROUP, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(SCHEDULER_GROUP, self.channel_name)

    async def job_update(self, event):
        """处理任务更新消息"""
        await self.send(text_data=json.dumps({
            'type': 'job_update',
            'data': event['message']
        }))
