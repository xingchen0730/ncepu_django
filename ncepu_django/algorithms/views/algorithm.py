from rest_framework import viewsets, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, JSONParser
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from ..models import Algorithm
from ..serializers import AlgorithmSerializer
from django.conf import settings
import os
from ..utils import CustomPagination, handle_zip_file_direct
import logging
import shutil
import json

logger = logging.getLogger(__name__)


class AlgorithmViewSet(viewsets.ModelViewSet):
    queryset = Algorithm.objects.all()
    serializer_class = AlgorithmSerializer
    pagination_class = CustomPagination
    parser_classes = (MultiPartParser, JSONParser)
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['name']
    search_fields = ['name', 'description']
    ordering_fields = ['created_at', 'updated_at', 'name']
    ordering = ['-created_at']

    def get_queryset(self):
        queryset = super().get_queryset()
        name = self.request.query_params.get('name', None)
        if name:
            queryset = queryset.filter(name__icontains=name)
        return queryset

    @action(detail=False, methods=['get'])
    def list_by_name(self, request):
        name = request.query_params.get('name', '')
        queryset = self.get_queryset()
        if name:
            queryset = queryset.filter(name__icontains=name)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['post'])
    def search(self, request):
        name = request.data.get('name', None)

        queryset = self.get_queryset()
        if name:
            queryset = queryset.filter(name__icontains=name)

        paginator = self.pagination_class()
        page_data = paginator.paginate_queryset(queryset, request)
        serializer = self.get_serializer(page_data, many=True)

        return paginator.get_paginated_response(serializer.data)

    def create(self, request, *args, **kwargs):
        file_obj = request.FILES.get('file')
        if not file_obj:
            return Response({'error': '请选择文件'}, status=400)

        if not file_obj.name.lower().endswith('.zip'):
            return Response({'error': '请上传zip文件'}, status=400)

        os.makedirs(settings.ALGORITHM_PATH, exist_ok=True)
        file_path = os.path.join(settings.ALGORITHM_PATH, file_obj.name)

        if os.path.exists(file_path):
            return Response({'error': '文件已存在'}, status=400)

        try:
            # 保存文件
            with open(file_path, 'wb+') as f:
                for chunk in file_obj.chunks():
                    f.write(chunk)

            extract_dir = handle_zip_file_direct(file_path)
            if not extract_dir:
                return Response({'error': '解压失败'}, status=400)
            # 删除zip文件
            os.remove(file_path)
            file_path = extract_dir

            config_file = os.path.join(file_path, "config.json")
            if not os.path.exists(config_file):
                return Response({'error': '配置文件不存在'}, status=400)

            with open(config_file, 'r', encoding='utf-8') as f:
                config_data = json.load(f)

            algorithm = {
                'name': config_data["name"],
                'description': config_data["description"],
                'library_location': file_path,
                'environment': config_data["conda_environment"],
                'entry_point': config_data["entry_point"],
                'parameter_description': config_data["parameters"],
                'created_at': timezone.now(),
                'updated_at': timezone.now(),
            }

            serializer = self.get_serializer(data=algorithm)
            if not serializer.is_valid():
                logger.error("验证错误:", serializer.errors)
                return Response(serializer.errors, status=400)

            self.perform_create(serializer)
            return Response(serializer.data, status=201)

        except Exception as e:
            logger.error("保存出错:", str(e))
            if os.path.exists(file_path):
                if os.path.isdir(file_path):
                    shutil.rmtree(file_path)
                else:
                    os.remove(file_path)
            return Response({'error': str(e)}, status=400)

    @action(detail=True, methods=['get'])
    def get_parameters(self, request, pk=None):
        """获取算法的 YAML 文件内容"""
        algorithm = self.get_object()
        return Response({'content': algorithm.parameter_description})
