import yaml
import logging
from pathlib import Path
from ncepu_django.algorithms.models import Algorithm

logger = logging.getLogger(__name__)


def parse_algorithm_config(config_path: Path) -> dict:
    """解析算法配置文件"""
    with open(config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)

    # 构造参数列表
    parameters = []
    for param in config.get('params', []):
        parameters.append({
            'name': param['name'],
            'type': param['type'],
            'default_value': param.get('default_value', ''),
            'description': param.get('description', '')
        })

    # 构造结果列表
    results = []
    for result in config.get('result', []):
        results.append({
            'code': result['code'],
            'name': result['name'],
            'type': result['type'],
            'description': result.get('description', '')
        })

    return {
        'name': config.get('name', ''),
        'description': config.get('description', ''),
        'library_location': str(config_path.parent),
        'parameter_json': parameters,
        'result_json': results
    }


def scan_algorithms(base_path: str):
    """扫描算法目录"""
    base_dir = Path(base_path)
    logger.info(f"开始扫描算法目录: {base_path}")

    for config_path in base_dir.rglob('config.yml'):
        try:
            algo_data = parse_algorithm_config(config_path)
            Algorithm.objects.update_or_create(
                library_location=algo_data['library_location'],
                defaults={
                    'name': algo_data['name'],
                    'description': algo_data['description'],
                    'parameter_json': algo_data['parameter_json'],
                    'result_json': algo_data['result_json']
                }
            )
            logger.info(f"成功加载算法: {algo_data['name']}")
        except Exception as e:
            logger.error(f"解析算法配置失败 {config_path}: {str(e)}")
