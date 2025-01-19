<template>
  <div class="p-6">
    <a-row :gutter="16">
      <!-- 左侧控制区域 -->
      <a-col :span="8">
        <a-card class="mb-4">
          <template #title>算法选择</template>
          <a-select
            v-model:value="selectedAlgorithmId"
            style="width: 100%"
            placeholder="请选择算法"
            @change="handleAlgorithmChange"
          >
            <a-select-option v-for="item in algorithms" :key="item.id" :value="item.id">
              {{ item.name }}
            </a-select-option>
          </a-select>
        </a-card>

        <a-card v-if="selectedAlgorithm" class="mb-4">
          <template #title>参数设置</template>
          <a-form :model="parameterValues" @finish="handleRun">
            <a-form-item
              v-for="param in selectedAlgorithm.parameter_json"
              :key="param.name"
              :label="param.name"
              :name="param.name"
              :rules="[{ required: true, message: '请输入参数值' }]"
            >
              <template v-if="param.type === 'int' || param.type === 'float'">
                <a-input-number
                  v-model:value="parameterValues[param.name]"
                  :placeholder="'请输入' + param.name"
                  style="width: 100%"
                />
              </template>
              <template v-else>
                <a-input v-model:value="parameterValues[param.name]" :placeholder="'请输入' + param.name" />
              </template>
            </a-form-item>

            <div class="flex gap-2">
              <a-button type="primary" html-type="submit" :loading="loading">执行</a-button>
              <a-button @click="refresh">刷新结果</a-button>
            </div>
          </a-form>
        </a-card>

        <a-card v-if="lastParams" class="mb-4">
          <template #title>历史参数</template>
          <template #extra>
            <a-button type="link" danger @click="clearResult"> 清除结果 </a-button>
          </template>
          <a-descriptions :column="1">
            <a-descriptions-item v-for="(value, key) in lastParams" :key="key" :label="key">
              {{ value }}
            </a-descriptions-item>
          </a-descriptions>
        </a-card>

        <a-card v-if="selectedAlgorithm" class="mb-4">
          <template #title>执行日志</template>
          <div class="h-48 p-2 overflow-y-auto rounded bg-gray-50">
            <div v-for="(msg, index) in executionLogs" :key="index" class="text-sm">
              {{ msg }}
            </div>
          </div>
        </a-card>
      </a-col>

      <!-- 右侧图表区域 -->
      <a-col :span="16">
        <a-card>
          <template #title>执行结果</template>
          <template #extra>
            <span v-if="resultTime">执行时间：{{ resultTime }}</span>
          </template>

          <div class="grid gap-4">
            <div v-for="chart in chartOptions" :key="chart.code" class="w-full">
              <a-card :title="chart.name" class="chart-container">
                <v-chart :option="chart.option" :autoresize="true" class="chart" />
              </a-card>
            </div>
          </div>
        </a-card>
      </a-col>
    </a-row>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, onUnmounted } from 'vue';
import { message } from 'ant-design-vue';
import { use } from 'echarts/core';
import { CanvasRenderer } from 'echarts/renderers';
import { LineChart } from 'echarts/charts';
import { GridComponent, TooltipComponent, LegendComponent, TitleComponent } from 'echarts/components';
import VChart from 'vue-echarts';
import type { Algorithm } from '@/types/algorithm';
import executionApi from '@/api/execution';
import algorithmApi from '@/api/algorithm';
import { createChartOption } from '@/utils/chart-helper';
import { wsService } from '@/utils/websocket';

// 注册必要的组件
use([CanvasRenderer, LineChart, GridComponent, TooltipComponent, LegendComponent, TitleComponent]);

// 状态定义
const loading = ref(false);
const algorithms = ref<Algorithm[]>([]);
const selectedAlgorithmId = ref<number>();
const selectedAlgorithm = ref<Algorithm>();
const parameterValues = reactive<Record<string, string | number>>({});
const lastParams = ref<Record<string, string | number>>();
const resultTime = ref<string>();
const chartOptions = ref<Array<{ name: string; code: string; option: any }>>([]);
const executionLogs = ref<string[]>([]);

// 计算属性
const hasValidAlgorithm = computed(() => selectedAlgorithm.value?.id != null);

// 方法定义
const handleAlgorithmChange = async (id: number) => {
  const algorithm = algorithms.value.find((a) => a.id === id);
  if (algorithm) {
    selectedAlgorithm.value = algorithm;
    // 重置并设置默认参数值
    algorithm.parameter_json.forEach((param) => {
      parameterValues[param.name] =
        param.type === 'int' || param.type === 'float' ? Number(param.default_value) : param.default_value;
    });
    await fetchLastResult(algorithm.id!);
  }
};

const handleRun = async () => {
  if (!hasValidAlgorithm.value) {
    message.warning('请先选择算法');
    return;
  }

  loading.value = true;
  try {
    // 清空之前的日志
    executionLogs.value = [];
    // 发送开始执行消息
    wsService.send({
      type: 'algorithm_start',
      algorithm_id: selectedAlgorithm.value!.id,
      parameters: parameterValues
    });

    await executionApi.dynamicRun(selectedAlgorithm.value!.id!, parameterValues);
    message.success('算法执行成功，请稍后刷新查看结果');
  } catch (error) {
    message.error('算法执行失败');
  } finally {
    loading.value = false;
  }
};

const refresh = async () => {
  if (hasValidAlgorithm.value) {
    await fetchLastResult(selectedAlgorithm.value!.id!);
  }
};

const fetchLastResult = async (algorithmId: number) => {
  try {
    const result = await executionApi.getResult(algorithmId);
    resultTime.value = result.created_at;
    lastParams.value = result.parameter_json;

    // 更新图表选项
    if (selectedAlgorithm.value) {
      chartOptions.value = selectedAlgorithm.value.result_json.map((item) =>
        createChartOption(item, selectedAlgorithm.value!, result.result_json[item.code])
      );
    }
  } catch (error) {
    message.error('获取结果失败');
  }
};

// 添加清除结果方法
const clearResult = () => {
  lastParams.value = undefined;
  resultTime.value = undefined;
  chartOptions.value = [];
};

// 初始化
const init = async () => {
  try {
    const data = await algorithmApi.getPage(1, 100);
    algorithms.value = data.results;
  } catch (error) {
    message.error('获取算法列表失败');
  }
};

// WebSocket 相关
onMounted(() => {
  wsService.connect();
  wsService.onMessage((data) => {
    if (data.type === 'algorithm_update') {
      executionLogs.value.push(data.message);
    }
  });
});

onUnmounted(() => {
  wsService.disconnect();
});

init();
</script>

<style scoped>
.chart-container {
  margin-bottom: 16px;
}

.chart {
  height: 400px;
  width: 100%;
}

:deep(.ant-card-body) {
  padding: 12px;
}
</style>
