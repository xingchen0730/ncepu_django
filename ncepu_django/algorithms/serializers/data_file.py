from rest_framework import serializers
from ..models import DataFile


class DataFileSerializer(serializers.ModelSerializer):
    class Meta:
        model = DataFile
        fields = '__all__'
        read_only_fields = ('file_size', 'created_at', 'updated_at')
