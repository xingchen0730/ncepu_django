from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
import logging

import os
import zipfile
import shutil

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


def handle_zip_file(zip_path):
    """处理 zip 文件，解压到同级目录"""
    extract_dir = os.path.splitext(zip_path)[0]
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            # 获取所有文件列表
            file_list = zip_ref.namelist()

            # 创建解压目录
            os.makedirs(extract_dir, exist_ok=True)

            # 解压文件，处理嵌套目录
            for file in file_list:
                # 获取文件名（去除路径）
                filename = os.path.basename(file)
                # 跳过目录
                if not filename:
                    continue

                # 读取文件内容
                content = zip_ref.read(file)
                # 直接写入到目标目录
                target_path = os.path.join(extract_dir, filename)
                with open(target_path, 'wb') as f:
                    f.write(content)

        return extract_dir
    except Exception as e:
        logger.error(f"处理 zip 文件失败: {str(e)}")
        if os.path.exists(extract_dir):
            shutil.rmtree(extract_dir)
        return None


def handle_zip_file_direct(zip_path):
    """处理 zip 文件，解压到同级目录"""
    extract_dir = os.path.dirname(zip_path)
    # current_dir = os.path.splitext(zip_path)[0]
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_dir)

        return os.path.splitext(zip_path)[0]
    except Exception as e:
        logger.error(f"处理 zip 文件失败: {str(e)}")
        if os.path.exists(extract_dir):
            shutil.rmtree(extract_dir)
        return None
