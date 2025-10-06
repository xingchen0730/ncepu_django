import os
from ncepu_django.algorithms.models import AlgorithmResult, Algorithm
from django.utils import timezone
from django.conf import settings
import subprocess
import json
import logging

logger = logging.getLogger(__name__)


def execute_algorithm(result: AlgorithmResult):
    """在指定的conda环境中执行算法"""
    CONDA_PATH = os.path.join(settings.CONDA_ROOT, 'bin/conda')
    PYTHON_PATH = os.path.join(settings.CONDA_ROOT, 'envs/{env_name}/bin/python')
    try:
        # 更新状态为运行中
        result.status = 'running'
        result.save()

        algorithm = Algorithm.objects.get(id=result.algorithm_id)
        if (algorithm is None):
            raise Exception("算法不存在")

        # 解析环境配置
        env_name = algorithm.environment

        params = {}
        for desc in algorithm.parameter_description:
            name = desc
            param_type = algorithm.parameter_description[desc]['type']
            value = result.parameter_value.get(name)

            if value is not None:
                if param_type == 'int':
                    value = int(value)
                elif param_type == 'float':
                    value = float(value)
                elif param_type == 'bool':
                    value = bool(value)
                params[name] = value

        # 获取当前环境的Python解释器路径
        python_path = PYTHON_PATH.format(env_name=env_name)
        # 构造执行命令
        cmd = [
            CONDA_PATH, 'run', '-n', env_name,
            python_path, '-c',
            f"""
import sys
import io
import json
import contextlib
sys.path.append('{algorithm.library_location}')
from {algorithm.entry_point.rsplit('.', 1)[0]} import {algorithm.entry_point.split('.')[-1]}

# 根据参数定义转换类型
params = {params}

# 捕获所有输出，只保留最后一行（函数返回值）
f = io.StringIO()
with contextlib.redirect_stdout(f):
    result = {algorithm.entry_point.split('.')[-1]}()
    print(json.dumps(result))

# 获取所有输出并只取最后一行
output = f.getvalue().strip().split('\\n')[-1]
print(output)
            """
        ]

        # 执行命令
        process = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=True
        )
        # 更新执行结果
        result.result_value = json.loads(process.stdout)
        result.status = 'completed'

    except subprocess.CalledProcessError as e:
        logger.error(f"算法执行失败: {e.stderr}")
        result.status = 'failed'
        result.error_message = e.stderr

    except Exception as e:
        logger.error(f"执行过程异常: {str(e)}", exc_info=True)
        result.status = 'failed'
        result.error_message = str(e)

    finally:
        result.completed_at = timezone.now()
        result.save()


def scan_pending_algorithms():
    """扫描并执行待处理的算法"""
    try:
        # 获取所有pending状态的记录，并加锁
        results = AlgorithmResult.objects.filter(status='pending').order_by('-started_at')[:10]  # 每次处理5条

        for result in results:
            try:
                execute_algorithm(result)
            except Exception as e:
                logger.error(f"处理算法执行记录失败: {str(e)}", exc_info=True)

    except Exception as e:
        logger.error(f"扫描待处理算法失败: {str(e)}", exc_info=True)
