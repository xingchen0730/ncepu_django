<template>
  <div class="p-6">
    <a-row :gutter="16">
      <!-- 左侧控制区域 -->
      <a-col :span="6">
        <a-card class="mb-4">
          <template #title>算法选择</template>
          <div class="space-y-4">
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

            <a-button type="primary" block @click="addCompare"> 增加对比结果 </a-button>

            <div v-if="compareList.length > 0" class="mt-4">
              <div class="mb-2 text-gray-500">已选择的算法：</div>
              <a-list :bordered="false">
                <a-list-item v-for="item in compareList" :key="item.id">
                  <template #actions>
                    <a-button type="link" danger @click="removeCompare(item)"> 移除 </a-button>
                  </template>
                  {{ item.name }}
                </a-list-item>
              </a-list>
            </div>
          </div>
        </a-card>
      </a-col>

      <!-- 右侧图表区域 -->
      <a-col :span="18">
        <a-card title="结果对比">
          <div class="space-y-4">
            <div v-for="chart in chartOptions" :key="chart.code" class="w-full">
              <a-card :title="chart.name">
                <v-chart :option="chart.option" autoresize class="chart" />
              </a-card>
            </div>
          </div>
        </a-card>
      </a-col>
    </a-row>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue';
import { message } from 'ant-design-vue';
import { use } from 'echarts/core';
import { CanvasRenderer } from 'echarts/renderers';
import { LineChart } from 'echarts/charts';
import { GridComponent, TooltipComponent, LegendComponent, TitleComponent } from 'echarts/components';
import VChart from 'vue-echarts';
import type { Algorithm } from '@/types/algorithm';
import executionApi from '@/api/execution';
import algorithmApi from '@/api/algorithm';
import { cloneDeep } from 'lodash-es';
import { createChartOption } from '@/utils/chart-helper';
import { constrainedMemory } from 'process';

// 注册 ECharts 组件
use([CanvasRenderer, LineChart, GridComponent, TooltipComponent, LegendComponent, TitleComponent]);
// 状态定义
const algorithms = ref<Algorithm[]>([]);
const selectedAlgorithmId = ref<number>();
const selectedAlgorithm = ref<Algorithm>();
const compareList = ref<Algorithm[]>([]);
const chartOptions = ref<Array<{ name: string; code: string; option: any }>>([]);

// 计算属性
const hasValidSelection = computed(() => selectedAlgorithm.value?.id != null);

// 方法定义
const handleAlgorithmChange = (id: number) => {
  const algorithm = algorithms.value.find((a) => a.id === id);
  if (algorithm) {
    selectedAlgorithm.value = algorithm;
  }
};

const addCompare = async () => {
  if (!hasValidSelection.value) {
    message.warning('请先选择算法');
    return;
  }

  const algorithm = selectedAlgorithm.value!;
  if (compareList.value.some((item) => item.id === algorithm.id)) {
    message.warning('该算法已添加');
    return;
  }

  try {
    const result = await executionApi.getLatest(algorithm.id!);
    if (!result) {
      message.warning('该算法暂时无结果');
      return;
    }
    compareList.value.push(algorithm);

    // 更新图表
    const resultData = result.result_value;
    const newChartOptions = cloneDeep(chartOptions.value);

    // 更新现有图表
    newChartOptions.forEach((chart) => {
      if (resultData[chart.code]) {
        chart.option = createChartOption(
          { name: chart.name, code: chart.code },
          algorithm,
          resultData[chart.code],
          chart.option.series
        ).option;
      }
    });

    // 添加新图表
    algorithm.result_description.forEach((item) => {
      const existingChart = newChartOptions.find((chart) => chart.code === item.code);
      if (!existingChart && resultData[item.code]) {
        newChartOptions.push(createChartOption(item, algorithm, resultData[item.code]));
      }
    });

    chartOptions.value = newChartOptions;
  } catch (error) {
    message.error('获取算法结果失败');
  }
};

// 添加移除对比方法
const removeCompare = async (algorithm: Algorithm) => {
  // 从对比列表中移除
  compareList.value = compareList.value.filter((item) => item.id !== algorithm.id);

  if (compareList.value.length === 0) {
    // 如果没有对比算法了，清空图表
    chartOptions.value = [];
    return;
  }

  try {
    // 重新构建图表
    const newChartOptions: Array<{ name: string; code: string; option: any }> = [];

    // 获取第一个算法的结果作为基础
    const baseAlgorithm = compareList.value[0];
    const baseResult = await executionApi.getLatest(baseAlgorithm.id!);

    // 为每个图表创建初始选项
    for (const item of baseAlgorithm.result_description) {
      if (baseResult.result_value[item.code]) {
        newChartOptions.push(createChartOption(item, baseAlgorithm, baseResult.result_value[item.code]));
      }
    }

    // 添加其他算法的数据
    for (let i = 1; i < compareList.value.length; i++) {
      const currentAlgorithm = compareList.value[i];
      const result = await executionApi.getLatest(currentAlgorithm.id!);

      newChartOptions.forEach((chart) => {
        if (result.result_value[chart.code]) {
          chart.option = createChartOption(
            { name: chart.name, code: chart.code },
            currentAlgorithm,
            result.result_value[chart.code],
            chart.option.series
          ).option;
        }
      });
    }

    chartOptions.value = newChartOptions;
    message.success('已移除算法对比');
  } catch (error) {
    message.error('更新图表失败');
  }
};

// 初始化
const init = async () => {
  try {
    const data = await algorithmApi.getList();
    algorithms.value = data;
  } catch (error) {
    console.error(error);
    message.error('获取算法列表失败');
  }
};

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
