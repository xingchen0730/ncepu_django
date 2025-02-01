from django.db import models
from django.core.validators import MinValueValidator


class DataFile(models.Model):
    name = models.CharField(max_length=255, verbose_name='文件名')
    file_path = models.CharField(max_length=255, verbose_name='文件路径')
    file_size = models.IntegerField(verbose_name='文件大小(字节)',
                                    validators=[MinValueValidator(1, message='文件大小必须大于0')])
    file_type = models.CharField(max_length=50, verbose_name='文件类型')
    description = models.TextField(blank=True, verbose_name='描述')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='上传时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '数据文件'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
        db_table = 'algorithms_data_file'
