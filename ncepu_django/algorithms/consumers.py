from channels.generic.websocket import AsyncWebsocketConsumer
import json

ALGORITHM_GROUP = "algorithm"


class AlgorithmConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.channel_layer.group_add(ALGORITHM_GROUP, self.channel_name)
        await self.accept()
        await self.send(text_data=json.dumps({
            'type': 'connection_established',
            'message': '连接成功'
        }))

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(ALGORITHM_GROUP, self.channel_name)

    async def algorithm_message(self, event):
        await self.send(text_data=json.dumps({
            'type': 'algorithm_update',
            'message': event['message']
        }))
