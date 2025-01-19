import yaml
import logging
from django.conf import settings
from ncepu_django.algorithms.models import Algorithm
import os

logger = logging.getLogger(__name__)


def scan_algorithm_task():
    """扫描算法目录的定时任务"""
    algorithm_path = settings.ALGORITHM_PATH
    scan_algorithms(algorithm_path)


def scan_algorithms(base_path: str):
    """扫描并加载算法"""
    for root, _, files in os.walk(base_path):
        if 'config.yml' in files:
            print(root)
            load_algorithms(root)


def load_algorithms(algorithm_path: str):
    """扫描并加载算法"""
    try:
        with open(os.path.join(algorithm_path, 'config.yml'), 'r', encoding='utf-8') as f:
            algo_data = yaml.safe_load(f)

        # 验证必要字段
        for field in Algorithm.YAML_FIELDS:
            if field == 'library_location':
                continue
            if field not in algo_data:
                raise ValueError(f"缺少必要字段: {field}")

        # 设置算法位置
        algo_data['library_location'] = algorithm_path

        Algorithm.objects.update_or_create(
            library_location=algo_data['library_location'],
            defaults={
                field: algo_data[field]
                for field in Algorithm.YAML_FIELDS
                if field != 'library_location'
            }
        )
        logger.info(f"成功加载算法: {algo_data['name']}")
    except Exception as e:
        logger.error(f"解析算法配置失败 {algorithm_path}: {str(e)}")
