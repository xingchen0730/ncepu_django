from django.db import models


class Algorithm(models.Model):
    name = models.CharField(max_length=255, verbose_name='算法名称')
    library_location = models.TextField(verbose_name='动态库位置')
    parameter_json = models.JSONField(default=list, verbose_name='参数列表说明')
    result_json = models.JSONField(default=list, verbose_name='返回值说明')
    description = models.TextField(blank=True, verbose_name='描述信息')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '算法'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return self.name


class AlgorithmResult(models.Model):
    algorithm = models.ForeignKey(
        Algorithm,
        on_delete=models.CASCADE,
        related_name='results',
        verbose_name='算法'
    )
    algorithm_name = models.CharField(max_length=255, verbose_name='算法名称')
    parameter_json = models.JSONField(default=dict, verbose_name='实际参数列表')
    result_json = models.JSONField(default=dict, verbose_name='返回值列表')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        verbose_name = '算法结果'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.algorithm_name} - {self.created_at}"


class SystemConfig(models.Model):
    key = models.CharField('配置键', max_length=50, unique=True)
    value = models.CharField('配置值', max_length=255)
    description = models.CharField('描述', max_length=255)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '系统配置'
        verbose_name_plural = verbose_name
        ordering = ['key']

    def __str__(self):
        return f"{self.key}: {self.value}"
