from rest_framework import serializers
from .models import Algorithm, AlgorithmResult, SystemConfig


class AlgorithmSerializer(serializers.ModelSerializer):
    class Meta:
        model = Algorithm
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at')


class AlgorithmResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = AlgorithmResult
        fields = '__all__'
        read_only_fields = ('created_at',)

    def validate_parameter_json(self, value):
        if not isinstance(value, dict):
            raise serializers.ValidationError("参数列表必须是字典格式")
        return value

    def validate_result_json(self, value):
        if not isinstance(value, dict):
            raise serializers.ValidationError("返回值列表必须是字典格式")
        return value


class SystemConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = SystemConfig
        fields = ['id', 'key', 'value', 'description', 'created_at', 'updated_at']
