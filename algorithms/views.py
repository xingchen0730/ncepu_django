from rest_framework import viewsets, filters, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import Algorithm, AlgorithmResult, SystemConfig
from .serializers import AlgorithmSerializer, AlgorithmResultSerializer, SystemConfigSerializer
from rest_framework.pagination import PageNumberPagination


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


class AlgorithmResultViewSet(viewsets.ModelViewSet):
    queryset = AlgorithmResult.objects.all()
    serializer_class = AlgorithmResultSerializer
    pagination_class = CustomPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['algorithm_id', 'algorithm_name']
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


class SystemConfigViewSet(viewsets.ModelViewSet):
    queryset = SystemConfig.objects.all()
    serializer_class = SystemConfigSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['key']
    search_fields = ['key', 'value', 'description']
    ordering_fields = ['key', 'created_at', 'updated_at']
