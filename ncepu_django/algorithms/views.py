from rest_framework import viewsets, filters, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import Algorithm, AlgorithmResult, SystemConfig
from .serializers import AlgorithmSerializer, AlgorithmResultSerializer, SystemConfigSerializer
from rest_framework.pagination import PageNumberPagination
from ncepu_django.utils.algorithm_parser import scan_algorithms
from django.conf import settings
from django.utils import timezone
import logging
from django.db import connection
from django.db import reset_queries
import time
import functools
import json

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
                algorithm=algorithm,
                algorithm_name=algorithm.name,
                parameter_json=request.data,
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

    @query_debugger
    @action(detail=False, methods=['post'])
    def list_with_latest_result(self, request):
        """获取算法列表及其最新执行结果"""
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT
                    a.id,
                    a.name,
                    a.library_location,
                    a.parameter_json,
                    a.result_json,
                    a.description,
                    a.created_at,
                    a.updated_at,
                    r.status as latest_status,
                    r.started_at as latest_started_at,
                    r.completed_at as latest_completed_at,
                    r.id as latest_result_id
                FROM algorithms_algorithm a
                LEFT JOIN (
                    SELECT r1.*
                    FROM algorithms_algorithmresult r1
                    INNER JOIN (
                        SELECT algorithm_id, MAX(started_at) as max_started_at
                        FROM algorithms_algorithmresult
                        GROUP BY algorithm_id
                    ) r2 ON r1.algorithm_id = r2.algorithm_id
                    AND r1.started_at = r2.max_started_at
                ) r ON a.id = r.algorithm_id
                ORDER BY a.created_at DESC
            """)
            columns = [col[0] for col in cursor.description]
            results = []
            for row in cursor.fetchall():
                result = dict(zip(columns, row))
                # 转换 JSON 字符串为 Python 对象
                result['parameter_json'] = json.loads(result['parameter_json'])
                result['result_json'] = json.loads(result['result_json'])
                # 格式化时间字段
                for field in ['created_at', 'updated_at', 'latest_started_at', 'latest_completed_at']:
                    if result.get(field):
                        result[field] = result[field].strftime('%Y-%m-%d %H:%M:%S')
                results.append(result)

        # 处理搜索条件
        name = request.data.get('name', '')
        if name:
            results = [r for r in results if name.lower() in r['name'].lower()]

        # 分页
        start = (int(request.data.get('page', 1)) - 1) * int(request.data.get('size', 10))
        end = start + int(request.data.get('size', 10))

        return Response({
            'count': len(results),
            'results': results[start:end],
            'page_size': int(request.data.get('size', 10)),
            'current_page': int(request.data.get('page', 1))
        })

    @action(detail=True, methods=['get'])
    def history(self, request, pk=None):
        """获取算法的历史执行记录"""
        algorithm = self.get_object()
        results = AlgorithmResult.objects.filter(
            algorithm=algorithm
        ).order_by('-started_at')[:10]  # 最近10条记录
        serializer = AlgorithmResultSerializer(results, many=True)
        return Response(serializer.data)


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
        """获取每个算法的最新结果"""
        algorithm_id = request.query_params.get('algorithm_id')
        if algorithm_id:
            result = self.get_queryset().filter(algorithm_id=algorithm_id).first()
            if result:
                serializer = self.get_serializer(result)
                return Response(serializer.data)
            return Response({'detail': '未找到结果'}, status=404)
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
