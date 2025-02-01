"""
URL configuration for ncepu_django project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.urls import path, include, re_path
from django.views.generic import TemplateView
from django.views.static import serve
from django.conf import settings
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from ncepu_django.users.views import UserViewSet
from ncepu_django.algorithms.views import AlgorithmViewSet, AlgorithmResultViewSet, SystemConfigViewSet, DataFileViewSet
from ncepu_django.scheduler.views import SchedulerViewSet
import os

router = DefaultRouter()
router.register(r'users', UserViewSet)
router.register(r'algorithm', AlgorithmViewSet)
router.register(r'algorithm-result', AlgorithmResultViewSet)
router.register(r'configs', SystemConfigViewSet)
router.register(r'scheduler', SchedulerViewSet, basename='scheduler')
router.register(r'data-file', DataFileViewSet)

urlpatterns = [
    path("", TemplateView.as_view(template_name="index.html"), name="index"),
    path('api/', include(router.urls)),
    path('api/token/login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # 添加静态文件服务
    re_path(r'^static/(?P<path>.*)$', serve, {'document_root': settings.STATIC_ROOT}),
    re_path(r'^assets/(?P<path>.*)$', serve, {'document_root': os.path.join(settings.STATIC_ROOT, 'assets')}),
]
