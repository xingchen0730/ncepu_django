from rest_framework import viewsets
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from ..models import DataFile
from ..serializers import DataFileSerializer
from django.conf import settings
import os


class DataFileViewSet(viewsets.ModelViewSet):
    queryset = DataFile.objects.all()
    serializer_class = DataFileSerializer
    parser_classes = (MultiPartParser, FormParser)

    def create(self, request, *args, **kwargs):
        file_obj = request.FILES.get('file')
        if not file_obj:
            return Response({'error': '请选择文件'}, status=400)

        data_dir = os.path.join(settings.BASE_DIR, 'data')
        os.makedirs(data_dir, exist_ok=True)

        file_path = os.path.join(data_dir, file_obj.name)
        with open(file_path, 'wb+') as f:
            for chunk in file_obj.chunks():
                f.write(chunk)

        data = {
            'name': file_obj.name,
            'file_path': file_path,
            'file_size': file_obj.size,
            'file_type': os.path.splitext(file_obj.name)[1],
            'description': request.data.get('description', '')
        }
        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response(serializer.data, status=201)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        if os.path.exists(instance.file_path):
            os.remove(instance.file_path)
        return super().destroy(request, *args, **kwargs)
