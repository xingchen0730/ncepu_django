from rest_framework import viewsets, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from django.db import connection
from ..models import AlgorithmResult, Algorithm
from ..serializers import AlgorithmResultSerializer
from ..utils import CustomPagination, logger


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
    def run(self, request, pk=None):
        """执行算法"""
        try:
            logger.info(f"开始执行算法，ID: {pk}, 参数: {request.data}")
            algorithm = Algorithm.objects.get(id=pk)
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
