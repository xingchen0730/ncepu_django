from django.db import models


class SystemConfig(models.Model):
    key = models.CharField('配置键', max_length=50, unique=True)
    value = models.CharField('配置值', max_length=255)
    description = models.CharField('描述', max_length=255)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '系统配置'
        verbose_name_plural = verbose_name
        ordering = ['-updated_at']
        db_table = 'algorithms_system_config'

    def __str__(self):
        return f"{self.key}: {self.value}"
