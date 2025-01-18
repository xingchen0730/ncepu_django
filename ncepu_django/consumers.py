from channels.generic.websocket import AsyncWebsocketConsumer
import json


class AlgorithmConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.channel_layer.group_add("algorithm", self.channel_name)
        await self.accept()
        await self.send(text_data=json.dumps({
            'type': 'connection_established',
            'message': '连接成功'
        }))

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard("algorithm", self.channel_name)

    async def receive(self, text_data):
        try:
            data = json.loads(text_data)
            if data.get('type') == 'algorithm_start':
                await self.channel_layer.group_send(
                    "algorithm",
                    {
                        'type': 'algorithm_message',
                        'message': f"开始执行算法 {data.get('algorithm_id')}，参数：{data.get('parameters')}"
                    }
                )
        except json.JSONDecodeError:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': '无效的消息格式'
            }))

    async def algorithm_message(self, event):
        await self.send(text_data=json.dumps({
            'type': 'algorithm_update',
            'message': event['message']
        }))
