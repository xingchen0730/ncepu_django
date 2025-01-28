from django.db import models


class Algorithm(models.Model):
    YAML_FIELDS = [
        'name',
        'library_location',
        'environment',
        'entry_point',
        'parameter_description',
        'result_description',
        'description'
    ]

    id = models.BigAutoField(primary_key=True, verbose_name='ID')
    name = models.CharField(max_length=100, unique=True, verbose_name='算法名称')
    library_location = models.CharField(max_length=255, verbose_name='算法位置')
    environment = models.CharField(max_length=255, verbose_name='运行环境')
    entry_point = models.CharField(max_length=255, verbose_name='入口函数')
    parameter_description = models.JSONField(default=dict, verbose_name='参数列表')
    result_description = models.JSONField(default=dict, verbose_name='返回值列表')
    description = models.TextField(blank=True, verbose_name='算法描述')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '算法'
        verbose_name_plural = verbose_name
        ordering = ['-updated_at']
        db_table = 'algorithms_algorithm'

    def __str__(self):
        return self.name
