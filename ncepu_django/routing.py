from django.urls import re_path
from .algorithms import consumers as algorithm_consumers
from .scheduler import consumers as scheduler_consumers

websocket_urlpatterns = [
    re_path(r'ws/algorithm/$', algorithm_consumers.AlgorithmConsumer.as_asgi()),
    re_path(r'ws/scheduler/$', scheduler_consumers.SchedulerConsumer.as_asgi()),
]
