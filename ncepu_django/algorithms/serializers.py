from rest_framework import serializers
from .models import Algorithm, AlgorithmResult, SystemConfig


class AlgorithmSerializer(serializers.ModelSerializer):
    created_at = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', read_only=True)
    updated_at = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', read_only=True)

    class Meta:
        model = Algorithm
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at')


class AlgorithmResultSerializer(serializers.ModelSerializer):
    started_at = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S')
    completed_at = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', required=False)

    class Meta:
        model = AlgorithmResult
        fields = '__all__'

    def validate_parameter_json(self, value):
        if not isinstance(value, dict):
            raise serializers.ValidationError("参数列表必须是字典格式")
        return value

    def validate_result_json(self, value):
        if not isinstance(value, dict):
            raise serializers.ValidationError("返回值列表必须是字典格式")
        return value


class SystemConfigSerializer(serializers.ModelSerializer):
    created_at = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', read_only=True)
    updated_at = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', read_only=True)

    class Meta:
        model = SystemConfig
        fields = ['id', 'key', 'value', 'description', 'created_at', 'updated_at']
