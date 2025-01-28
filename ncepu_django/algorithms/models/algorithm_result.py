from django.db import models
from django.utils import timezone


class AlgorithmResult(models.Model):
    STATUS_CHOICES = (
        ('pending', '等待执行'),
        ('running', '执行中'),
        ('completed', '已完成'),
        ('failed', '执行失败')
    )

    id = models.BigAutoField(primary_key=True, verbose_name='ID')
    algorithm_id = models.IntegerField(verbose_name='算法ID')
    algorithm_name = models.CharField(max_length=255, verbose_name='算法名称')
    parameter_value = models.JSONField(default=dict, verbose_name='实际参数列表')
    result_value = models.JSONField(default=dict, verbose_name='返回值列表')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='执行状态')
    error_message = models.TextField(blank=True, verbose_name='错误信息')
    started_at = models.DateTimeField(null=True, blank=True, verbose_name='开始时间', default=timezone.now)
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name='完成时间')

    class Meta:
        verbose_name = '算法结果'
        verbose_name_plural = verbose_name
        ordering = ['-started_at']
        db_table = 'algorithms_algorithm_result'

    def __str__(self):
        return f"{self.algorithm_name} - {self.started_at}"
