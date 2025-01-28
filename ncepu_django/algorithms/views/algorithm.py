from rest_framework import viewsets, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from ..models import Algorithm
from ..serializers import AlgorithmSerializer
from ncepu_django.utils.scan_algorithms import scan_algorithms, load_algorithms
from django.conf import settings
import yaml
import os
from django.core.exceptions import ValidationError
from ..utils import CustomPagination


class AlgorithmViewSet(viewsets.ModelViewSet):
    queryset = Algorithm.objects.all()
    serializer_class = AlgorithmSerializer
    pagination_class = CustomPagination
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

    @action(detail=False, methods=['post'])
    def reload(self, request):
        """手动触发算法扫描"""
        try:
            scan_algorithms(settings.ALGORITHM_PATH)
            return Response({'message': '算法加载成功'})
        except Exception as e:
            return Response({'error': str(e)}, status=400)

    @action(detail=True, methods=['get'])
    def get_yaml(self, request, pk=None):
        """获取算法的 YAML 文件内容"""
        algorithm = self.get_object()
        yaml_path = os.path.join(algorithm.library_location, "config.yml")
        try:
            with open(yaml_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return Response({'content': content})
        except Exception as e:
            return Response({'error': str(e)}, status=400)

    @action(detail=True, methods=['post'])
    def update_yaml(self, request, pk=None):
        """更新算法的 YAML 文件内容"""
        algorithm = self.get_object()
        yaml_content = request.data.get('content')

        try:
            # 验证 YAML 格式
            yaml_data = yaml.safe_load(yaml_content)
            for field in Algorithm.YAML_FIELDS:
                if field == 'library_location':
                    continue
                if field not in yaml_data:
                    raise ValidationError(f"缺少必要字段: {field}")

            # 写入 YAML 文件
            yaml_path = os.path.join(algorithm.library_location, "config.yml")
            with open(yaml_path, 'w', encoding='utf-8') as f:
                f.write(yaml_content)

            # 重新扫描更新数据库
            load_algorithms(algorithm.library_location)

            return Response({'message': '更新成功'})
        except yaml.YAMLError as e:
            return Response({'error': f'YAML 格式错误: {str(e)}'}, status=400)
        except ValidationError as e:
            return Response({'error': str(e)}, status=400)
        except Exception as e:
            return Response({'error': f'更新失败: {str(e)}'}, status=400)
