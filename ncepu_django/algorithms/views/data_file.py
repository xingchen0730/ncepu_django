from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.parsers import MultiPartParser, JSONParser
from rest_framework.response import Response
from ..models import DataFile
from ..serializers import DataFileSerializer
from ..utils import CustomPagination
from django.conf import settings
import os
import zipfile
import logging
import shutil

logger = logging.getLogger(__name__)


class DataFileViewSet(viewsets.ModelViewSet):
    queryset = DataFile.objects.all()
    serializer_class = DataFileSerializer
    pagination_class = CustomPagination
    parser_classes = (MultiPartParser, JSONParser)

    def handle_zip_file(self, zip_path):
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

    def create(self, request, *args, **kwargs):
        file_obj = request.FILES.get('file')
        if not file_obj:
            return Response({'error': '请选择文件'}, status=400)

        os.makedirs(settings.DATA_PATH, exist_ok=True)
        file_path = os.path.join(settings.DATA_PATH, file_obj.name)

        if os.path.exists(file_path):
            return Response({'error': '文件已存在'}, status=400)

        try:
            # 保存文件
            with open(file_path, 'wb+') as f:
                for chunk in file_obj.chunks():
                    f.write(chunk)

            if file_obj.name.lower().endswith('.zip'):
                extract_dir = self.handle_zip_file(file_path)
                if not extract_dir:
                    return Response({'error': '解压失败'}, status=400)
                # 删除zip文件
                os.remove(file_path)
                file_path = extract_dir

            file_info = {
                'name': file_obj.name,
                'file_path': file_path,
                'file_size': file_obj.size,
                'file_type': os.path.splitext(file_obj.name)[1].lstrip('.'),
                'description': '',
                'analysis_script': ''
            }

            serializer = self.get_serializer(data=file_info)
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

    @action(detail=False, methods=['post'])
    def search(self, request):
        queryset = self.get_queryset()

        paginator = self.pagination_class()
        page_data = paginator.paginate_queryset(queryset, request)
        serializer = self.get_serializer(page_data, many=True)

        return paginator.get_paginated_response(serializer.data)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        try:
            # 删除原始文件
            if os.path.exists(instance.file_path):
                os.remove(instance.file_path)

            # 如果是 zip 文件，删除解压目录
            if instance.file_type == 'zip':
                extract_dir = os.path.join(settings.DATA_PATH,
                                           os.path.splitext(instance.name)[0])
                if os.path.exists(extract_dir):
                    shutil.rmtree(extract_dir)

            return super().destroy(request, *args, **kwargs)
        except Exception as e:
            logger.error(f"删除文件失败: {str(e)}")
            return Response({'error': str(e)}, status=400)

    @action(detail=True, methods=['post'])
    def update_detail(self, request, pk=None):
        """更新文件描述"""
        instance = self.get_object()
        description = request.data.get('description')
        if description is None:
            return Response({'error': '描述内容不能为空'}, status=400)

        instance.description = description
        instance.save()
        return Response({'message': '更新成功'})

    @action(detail=True, methods=['post'])
    def update_script(self, request, pk=None):
        """更新分析脚本"""
        instance = self.get_object()
        script = request.data.get('script')
        if not script:
            return Response({'error': '脚本内容不能为空'}, status=400)

        instance.analysis_script = script
        instance.save()
        return Response({'message': '脚本更新成功'})
