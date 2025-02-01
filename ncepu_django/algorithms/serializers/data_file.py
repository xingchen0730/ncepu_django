from rest_framework import serializers
from ..models import DataFile


class DataFileSerializer(serializers.ModelSerializer):
    def validate_file_size(self, value):
        if value <= 0:
            raise serializers.ValidationError("文件大小必须大于0")
        return value

    def validate_file_type(self, value):
        allowed_types = ['zip', 'mat']
        if value.lower() not in allowed_types:
            raise serializers.ValidationError(f"不支持的文件类型，允许的类型: {', '.join(allowed_types)}")
        return value.lower()

    class Meta:
        model = DataFile
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at')
