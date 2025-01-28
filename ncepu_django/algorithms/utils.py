from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
import logging
from django.db import connection
from django.db import reset_queries
import time
import functools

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
