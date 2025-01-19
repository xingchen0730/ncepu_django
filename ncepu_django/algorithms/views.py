from rest_framework import viewsets, filters, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import Algorithm, AlgorithmResult, SystemConfig
from .serializers import AlgorithmSerializer, AlgorithmResultSerializer, SystemConfigSerializer
from rest_framework.pagination import PageNumberPagination
from ncepu_django.utils.scan_algorithms import scan_algorithms, load_algorithms
from django.conf import settings
from django.utils import timezone
import logging
from django.db import connection
from django.db import reset_queries
import time
import functools
import yaml
import os
from django.core.exceptions import ValidationError

logger = logging.getLogger(__name__)


class CustomPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100

    def get_paginated_response(self, data):
        return Response({
            'count': self.page.paginator.count,
            'next': self.get_next_link(),
            'previous': self.get_previous_link(),
            'page_size': self.get_page_size(self.request),  # 每页条数
            'current_page': self.page.number,               # 当前页码
            'results': data
        })


def query_debugger(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        reset_queries()
        number_of_start_queries = len(connection.queries)
        start = time.perf_counter()
        result = func(*args, **kwargs)
        end = time.perf_counter()
        number_of_end_queries = len(connection.queries)
        print(f"Function : {func.__name__}")
        print(f"Number of Queries : {number_of_end_queries - number_of_start_queries}")
        print(f"Finished in : {(end - start):.2f}s")
        print("Queries:")
        for query in connection.queries:
            print(f"\n{query['sql']}")
        return result
    return wrapper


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

    @action(detail=True, methods=['post'])
    def run(self, request, pk=None):
        """执行算法"""
        try:
            logger.info(f"开始执行算法，ID: {pk}, 参数: {request.data}")
            algorithm = self.get_object()
            result = AlgorithmResult.objects.create(
                algorithm_id=algorithm.id,
                algorithm_name=algorithm.name,
                parameter_value=request.data,
                status='pending',
                started_at=timezone.now()
            )
            logger.info(f"创建执行记录成功，ID: {result.id}")
            return Response({'message': '算法开始执行', 'result_id': result.id})
        except Exception as e:
            logger.error(f"执行算法失败: {str(e)}", exc_info=True)
            return Response(
                {'error': f'执行算法失败: {str(e)}'},
                status=400
            )

    @action(detail=False, methods=['post'])
    def list_with_latest_result(self, request):
        """获取算法列表及其最新执行结果"""
        name = request.data.get('name')
        page = int(request.data.get('page', 1))
        size = int(request.data.get('size', 10))
        offset = (page - 1) * size

        with connection.cursor() as cursor:
            # 先获取总数
            if name:
                count_sql = """
                    SELECT COUNT(1)
                    FROM algorithms_algorithm a
                    WHERE a.name ILIKE %s
                """
                cursor.execute(count_sql, [f'%{name}%'])
            else:
                count_sql = """
                    SELECT COUNT(1)
                    FROM algorithms_algorithm
                """
                cursor.execute(count_sql)
            total = cursor.fetchone()[0]

            # 获取分页数据
            base_sql = """
                SELECT
                    a.id as algorithm_id,
                    a.name as algorithm_name,
                    r1.parameter_value,
                    r1.result_value,
                    r1.status,
                    r1.started_at,
                    r1.completed_at,
                    r1.error_message
                FROM
                    algorithms_algorithm a
                LEFT JOIN algorithms_algorithm_result r1
                    ON a.id = r1.algorithm_id
                    AND (r1.algorithm_id, r1.started_at) IN (
                        SELECT
                            algorithm_id, MAX(started_at) as max_started_at
                        FROM algorithms_algorithm_result
                        GROUP BY algorithm_id
                    )
                {where_clause}
                ORDER BY a.created_at DESC
                LIMIT %s OFFSET %s
            """

            if name:
                where_clause = "WHERE a.name ILIKE %s"
                cursor.execute(
                    base_sql.format(where_clause=where_clause),
                    [f'%{name}%', size, offset]
                )
            else:
                where_clause = ""
                cursor.execute(
                    base_sql.format(where_clause=where_clause),
                    [size, offset]
                )

            columns = [col[0] for col in cursor.description]
            results = []
            for row in cursor.fetchall():
                result = dict(zip(columns, row))
                # 格式化时间字段
                for field in ['started_at', 'completed_at']:
                    if result.get(field):
                        result[field] = result[field].strftime('%Y-%m-%d %H:%M:%S')
                results.append(result)

        return Response({
            'count': total,
            'results': results,
            'page_size': int(request.data.get('size', 10)),
            'current_page': int(request.data.get('page', 1))
        })

    @action(detail=True, methods=['get'])
    def history(self, request, pk=None):
        """获取算法的历史执行记录"""
        results = AlgorithmResult.objects.filter(
            algorithm_id=pk
        ).order_by('-started_at')[:10]  # 最近10条记录
        serializer = AlgorithmResultSerializer(results, many=True)
        return Response(serializer.data)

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


class AlgorithmResultViewSet(viewsets.ModelViewSet):
    queryset = AlgorithmResult.objects.all()
    serializer_class = AlgorithmResultSerializer
    pagination_class = CustomPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['algorithm_id', 'algorithm_name', 'status']
    search_fields = ['algorithm_name']
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    @action(detail=False, methods=['get'])
    def latest(self, request):
        """获取算法的最新执行结果"""
        algorithm_id = request.query_params.get('algorithm_id')
        if algorithm_id:
            result = self.get_queryset().filter(
                algorithm_id=algorithm_id
            ).order_by('-started_at').first()
            if result:
                serializer = self.get_serializer(result)
                return Response(serializer.data)
            return Response()
        return Response({'detail': '请提供 algorithm_id'}, status=400)

    @action(detail=True, methods=['post'])
    def execute(self, request, pk=None):
        """执行算法"""
        result = self.get_object()
        if result.status == 'running':
            return Response({'error': '算法正在执行中'}, status=400)

        try:
            result.status = 'running'
            result.started_at = timezone.now()
            result.save()

            # TODO: 实际的算法执行逻辑

            result.status = 'completed'
            result.completed_at = timezone.now()
            result.save()
            return Response({'message': '算法执行成功'})
        except Exception as e:
            result.status = 'failed'
            result.error_message = str(e)
            result.completed_at = timezone.now()
            result.save()
            return Response({'error': str(e)}, status=400)


class SystemConfigViewSet(viewsets.ModelViewSet):
    queryset = SystemConfig.objects.all()
    serializer_class = SystemConfigSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['key']
    search_fields = ['key', 'value', 'description']
    ordering_fields = ['key', 'created_at', 'updated_at']
