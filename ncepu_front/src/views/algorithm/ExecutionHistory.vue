<template>
  <div class="flex flex-col p-6 min-h-full bg-gray-50">
    <!-- 页面标题 -->
    <div class="flex justify-between items-center mb-6">
      <div>
        <h1 class="text-2xl font-bold text-gray-800">算法执行历史</h1>
        <p class="mt-1 text-gray-600">查看所有算法的执行历史记录</p>
      </div>
      <a-button @click="goBack" class="flex gap-2 items-center">
        <template #icon>
          <ArrowLeftOutlined />
        </template>
        返回
      </a-button>
    </div>

    <!-- 搜索和筛选区域 -->
    <a-card class="mb-4">
      <a-form layout="inline" class="flex flex-wrap justify-between items-end">
        <div class="flex flex-wrap gap-4">
          <a-form-item label="执行状态">
            <a-select v-model:value="searchForm.status" placeholder="请选择状态" allow-clear style="width: 150px">
              <a-select-option value="">全部状态</a-select-option>
              <a-select-option value="pending">等待执行</a-select-option>
              <a-select-option value="running">执行中</a-select-option>
              <a-select-option value="completed">已完成</a-select-option>
              <a-select-option value="failed">执行失败</a-select-option>
            </a-select>
          </a-form-item>
        </div>
        <div class="flex gap-2">
          <a-button @click="handleReset">重置</a-button>
          <a-button type="primary" @click="handleSearch" :loading="loading">搜索</a-button>
        </div>
      </a-form>
    </a-card>

    <!-- 统计卡片 -->
    <div class="grid grid-cols-1 gap-4 mb-6 md:grid-cols-4">
      <a-card class="text-center">
        <div class="text-2xl font-bold text-blue-600">{{ statistics.total }}</div>
        <div class="text-gray-600">总执行次数</div>
      </a-card>
      <a-card class="text-center">
        <div class="text-2xl font-bold text-green-600">{{ statistics.completed }}</div>
        <div class="text-gray-600">成功执行</div>
      </a-card>
      <a-card class="text-center">
        <div class="text-2xl font-bold text-red-600">{{ statistics.failed }}</div>
        <div class="text-gray-600">执行失败</div>
      </a-card>
      <a-card class="text-center">
        <div class="text-2xl font-bold text-orange-600">{{ statistics.running }}</div>
        <div class="text-gray-600">正在执行</div>
      </a-card>
    </div>

    <!-- 表格区域 -->
    <a-card class="flex-1">
      <div class="flex justify-between items-center mb-4">
        <span class="text-lg font-medium">执行记录</span>
        <a-button type="primary" @click="refreshData" :loading="loading">
          <template #icon>
            <ReloadOutlined />
          </template>
          刷新
        </a-button>
      </div>

      <a-table
        :columns="columns"
        :data-source="executionHistory"
        :pagination="pagination"
        :loading="loading"
        @change="handleTableChange"
        :scroll="{ x: 1200 }"
        size="middle"
      >
        <template #headerCell="{ column }">
          <span class="font-medium text-gray-700">{{ column.title }}</span>
        </template>

        <template #bodyCell="{ column, record }">
          <!-- 算法名称 -->
          <template v-if="column.key === 'algorithm_name'">
            <div class="font-medium text-blue-600">{{ record.algorithm_name }}</div>
          </template>

          <!-- 执行状态 -->
          <template v-if="column.key === 'status'">
            <a-tag :color="getStatusColor(record.status)" class="cursor-pointer">
              {{ getStatusText(record.status) }}
            </a-tag>
          </template>

          <!-- 执行时间 -->
          <template v-if="column.key === 'started_at'">
            <div class="text-sm">
              <div class="font-medium">{{ record.started_at }}</div>
            </div>
          </template>

          <!-- 完成时间 -->
          <template v-if="column.key === 'completed_at'">
            <div class="text-sm">
              <div v-if="record.completed_at" class="font-medium">{{ record.completed_at }}</div>
              <div v-else class="text-gray-400">-</div>
            </div>
          </template>

          <!-- 执行时长 -->
          <template v-if="column.key === 'duration'">
            <div class="text-sm">
              <div v-if="record.completed_at" class="font-medium">{{ getDuration(record.started_at, record.completed_at) }}</div>
              <div v-else class="text-gray-400">-</div>
            </div>
          </template>

          <!-- 参数 -->
          <template v-if="column.key === 'parameter_value'">
            <a-button type="link" size="small" @click="showParameter(record.parameter_value)"> 查看参数 </a-button>
          </template>

          <!-- 结果 -->
          <template v-if="column.key === 'result_value'">
            <template v-if="record.status === 'completed'">
              <a-button type="link" size="small" @click="showResultDetail(record.result_value)"> 查看结果 </a-button>
            </template>
            <template v-else-if="record.status === 'failed'">
              <a-button type="link" size="small" danger @click="showErrorDetail(record.error_message)"> 查看错误 </a-button>
            </template>
            <template v-else>
              <span class="text-gray-400">-</span>
            </template>
          </template>
        </template>
      </a-table>
    </a-card>

    <!-- 参数详情弹窗 -->
    <a-modal v-model:open="parameterVisible" title="执行参数" width="800px" :footer="null">
      <pre class="overflow-auto p-4 max-h-96 text-sm bg-gray-50 rounded">{{ formatJson(parameterJson) }}</pre>
    </a-modal>

    <!-- 执行结果弹窗 -->
    <a-modal v-model:open="resultVisible" title="执行结果" width="1400px" :footer="null">
      <div v-if="resultJson" class="space-y-6">
        <!-- 训练配置信息 -->
        <div
          v-if="resultJson.config"
          class="p-6 bg-gradient-to-r from-gray-50 to-gray-100 rounded-xl border border-gray-200 shadow-sm"
        >
          <h3 class="flex items-center mb-4 text-lg font-semibold text-gray-800">
            <div class="mr-3 w-1 h-6 bg-gray-500 rounded-full"></div>
            训练配置
          </h3>
          <div class="grid grid-cols-2 gap-6 md:grid-cols-4">
            <div class="p-4 bg-white rounded-lg border border-gray-100">
              <div class="mb-1 text-sm text-gray-500">优化器</div>
              <div class="font-semibold text-gray-800">{{ resultJson.config.optimizer }}</div>
            </div>
            <div class="p-4 bg-white rounded-lg border border-gray-100">
              <div class="mb-1 text-sm text-gray-500">学习率</div>
              <div class="font-semibold text-gray-800">{{ resultJson.config.optimizer_params?.lr }}</div>
            </div>
            <div class="p-4 bg-white rounded-lg border border-gray-100">
              <div class="mb-1 text-sm text-gray-500">批次大小</div>
              <div class="font-semibold text-gray-800">{{ resultJson.config.batch_size }}</div>
            </div>
            <div class="p-4 bg-white rounded-lg border border-gray-100">
              <div class="mb-1 text-sm text-gray-500">训练轮数</div>
              <div class="font-semibold text-gray-800">{{ resultJson.config.epochs }}</div>
            </div>
          </div>
        </div>

        <!-- 指标概览 -->
        <div v-if="resultJson.evaluation_results?.metrics" class="grid grid-cols-2 gap-4 md:grid-cols-4">
          <div
            class="p-6 text-center bg-gradient-to-br from-blue-50 to-blue-100 rounded-xl border border-blue-200 shadow-sm transition-shadow hover:shadow-md"
          >
            <div class="mb-2 text-3xl font-bold text-blue-600">
              {{ formatMetric(resultJson.evaluation_results.metrics.accuracy) }}
            </div>
            <div class="font-medium text-gray-600">准确率</div>
          </div>
          <div
            class="p-6 text-center bg-gradient-to-br from-green-50 to-green-100 rounded-xl border border-green-200 shadow-sm transition-shadow hover:shadow-md"
          >
            <div class="mb-2 text-3xl font-bold text-green-600">
              {{ formatMetric(resultJson.evaluation_results.metrics.precision) }}
            </div>
            <div class="font-medium text-gray-600">精确率</div>
          </div>
          <div
            class="p-6 text-center bg-gradient-to-br from-orange-50 to-orange-100 rounded-xl border border-orange-200 shadow-sm transition-shadow hover:shadow-md"
          >
            <div class="mb-2 text-3xl font-bold text-orange-600">
              {{ formatMetric(resultJson.evaluation_results.metrics.recall) }}
            </div>
            <div class="font-medium text-gray-600">召回率</div>
          </div>
          <div
            class="p-6 text-center bg-gradient-to-br from-purple-50 to-purple-100 rounded-xl border border-purple-200 shadow-sm transition-shadow hover:shadow-md"
          >
            <div class="mb-2 text-3xl font-bold text-purple-600">
              {{ formatMetric(resultJson.evaluation_results.metrics.f1_score) }}
            </div>
            <div class="font-medium text-gray-600">F1-Score</div>
          </div>
        </div>

        <!-- 图表区域 -->
        <div class="space-y-6">
          <!-- 混淆矩阵 -->
          <div class="p-6 bg-white rounded-xl border border-gray-100 shadow-sm">
            <h3 class="flex items-center mb-4 text-lg font-semibold text-gray-800">
              <div class="mr-3 w-1 h-6 bg-blue-500 rounded-full"></div>
              混淆矩阵
            </h3>
            <div ref="confusionMatrixRef" style="width: 100%; height: 380px"></div>
          </div>

          <!-- 训练曲线 -->
          <div class="p-6 bg-white rounded-xl border border-gray-100 shadow-sm">
            <h3 class="flex items-center mb-4 text-lg font-semibold text-gray-800">
              <div class="mr-3 w-1 h-6 bg-green-500 rounded-full"></div>
              训练曲线
            </h3>
            <div ref="trainingCurveRef" style="width: 100%; height: 380px"></div>
          </div>
        </div>

        <!-- 训练信息 -->
        <div class="grid grid-cols-1 gap-4 md:grid-cols-3">
          <div
            v-if="resultJson.device_used"
            class="p-5 bg-gradient-to-br from-blue-50 to-blue-100 rounded-xl border border-blue-200"
          >
            <div class="flex items-center mb-2">
              <div class="flex justify-center items-center mr-3 w-8 h-8 bg-blue-500 rounded-lg">
                <span class="text-sm font-bold text-white">GPU</span>
              </div>
              <h4 class="font-semibold text-gray-800">训练设备</h4>
            </div>
            <div class="text-lg font-medium text-blue-700">{{ resultJson.device_used.toUpperCase() }}</div>
          </div>
          <div
            v-if="resultJson.save_timestamp"
            class="p-5 bg-gradient-to-br from-green-50 to-green-100 rounded-xl border border-green-200"
          >
            <div class="flex items-center mb-2">
              <div class="flex justify-center items-center mr-3 w-8 h-8 bg-green-500 rounded-lg">
                <span class="text-sm font-bold text-white">⏰</span>
              </div>
              <h4 class="font-semibold text-gray-800">保存时间</h4>
            </div>
            <div class="text-sm text-green-700">{{ formatTimestamp(resultJson.save_timestamp) }}</div>
          </div>
          <div
            v-if="resultJson.evaluation_results?.metrics?.confusion_matrix"
            class="p-5 bg-gradient-to-br from-purple-50 to-purple-100 rounded-xl border border-purple-200"
          >
            <div class="flex items-center mb-2">
              <div class="flex justify-center items-center mr-3 w-8 h-8 bg-purple-500 rounded-lg">
                <span class="text-sm font-bold text-white">{{
                  resultJson.evaluation_results.metrics.confusion_matrix.length
                }}</span>
              </div>
              <h4 class="font-semibold text-gray-800">分类数量</h4>
            </div>
            <div class="text-lg font-medium text-purple-700">
              {{ resultJson.evaluation_results.metrics.confusion_matrix.length }} 个类别
            </div>
          </div>
        </div>
      </div>
    </a-modal>

    <!-- 错误详情弹窗 -->
    <a-modal v-model:open="errorDetailVisible" title="错误详情" width="800px" :footer="null">
      <pre class="p-4 max-h-96 text-red-500 whitespace-pre-wrap bg-red-50 rounded">{{ selectedError }}</pre>
    </a-modal>

    <!-- 详情弹窗 -->
    <a-modal v-model:open="detailVisible" title="执行详情" width="1000px" :footer="null">
      <div v-if="selectedRecord" class="space-y-4">
        <a-descriptions :column="2" bordered>
          <a-descriptions-item label="算法名称">{{ selectedRecord.algorithm_name }}</a-descriptions-item>
          <a-descriptions-item label="执行状态">
            <a-tag :color="getStatusColor(selectedRecord.status)">
              {{ getStatusText(selectedRecord.status) }}
            </a-tag>
          </a-descriptions-item>
          <a-descriptions-item label="开始时间">{{ selectedRecord.started_at }}</a-descriptions-item>
          <a-descriptions-item label="完成时间">{{ selectedRecord.completed_at || '-' }}</a-descriptions-item>
          <a-descriptions-item label="执行时长">
            {{ selectedRecord.completed_at ? getDuration(selectedRecord.started_at, selectedRecord.completed_at) : '-' }}
          </a-descriptions-item>
          <a-descriptions-item label="错误信息" v-if="selectedRecord.error_message">
            <span class="text-red-500">{{ selectedRecord.error_message }}</span>
          </a-descriptions-item>
        </a-descriptions>

        <div class="grid grid-cols-1 gap-4 md:grid-cols-2">
          <div>
            <h4 class="mb-2 font-medium">执行参数</h4>
            <pre class="overflow-auto p-3 max-h-64 text-sm bg-gray-50 rounded">{{
              formatJson(selectedRecord.parameter_value)
            }}</pre>
          </div>
          <div v-if="selectedRecord.status === 'completed'">
            <h4 class="mb-2 font-medium">执行结果</h4>
            <pre class="overflow-auto p-3 max-h-64 text-sm bg-gray-50 rounded">{{ formatJson(selectedRecord.result_value) }}</pre>
          </div>
        </div>
      </div>
    </a-modal>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, computed, nextTick } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { message, Modal } from 'ant-design-vue';
import { ReloadOutlined, ArrowLeftOutlined } from '@ant-design/icons-vue';
import * as echarts from 'echarts';
import type { AlgorithmResult } from '@/types/algorithm';
import executionApi from '@/api/execution';
import { wsService } from '@/utils/websocket';

const route = useRoute();
const router = useRouter();

const algorithmId = computed(() => route.params.id);

// 图表引用
const confusionMatrixRef = ref<HTMLElement>();
const trainingCurveRef = ref<HTMLElement>();
const rocCurveRef = ref<HTMLElement>();

// 分页配置
const pagination = reactive({
  current: 1,
  pageSize: 20,
  total: 0,
  showSizeChanger: true,
  showQuickJumper: true,
  showTotal: (total: number, range: [number, number]) => `第 ${range[0]}-${range[1]} 条，共 ${total} 条记录`
});

// 表格列配置
const columns = [
  {
    title: '算法名称',
    dataIndex: 'algorithm_name',
    key: 'algorithm_name',
    width: 150,
    fixed: 'left'
  },
  {
    title: '状态',
    key: 'status',
    dataIndex: 'status',
    width: 100,
    align: 'center'
  },
  {
    title: '开始时间',
    dataIndex: 'started_at',
    key: 'started_at',
    width: 150
  },
  {
    title: '完成时间',
    dataIndex: 'completed_at',
    key: 'completed_at',
    width: 150
  },
  {
    title: '执行时长',
    key: 'duration',
    width: 120,
    align: 'center'
  },
  {
    title: '参数',
    key: 'parameter_value',
    dataIndex: 'parameter_value',
    width: 100,
    align: 'center'
  },
  {
    title: '结果',
    key: 'result_value',
    dataIndex: 'result_value',
    width: 100,
    align: 'center'
  }
];

// 数据状态
const executionHistory = ref<AlgorithmResult[]>([]);
const loading = ref(false);

// 搜索表单
const searchForm = reactive({
  algorithm_name: '',
  status: '',
  dateRange: null as any
});

// 统计信息
const statistics = reactive({
  total: 0,
  completed: 0,
  failed: 0,
  running: 0
});

// 弹窗状态
const parameterVisible = ref(false);
const parameterJson = ref<Record<string, any> | null>(null);
const resultVisible = ref(false);
const resultJson = ref<Record<string, any> | null>(null);
const errorDetailVisible = ref(false);
const selectedError = ref('');
const detailVisible = ref(false);
const selectedRecord = ref<AlgorithmResult | null>(null);

// 获取执行历史数据
const fetchExecutionHistory = async () => {
  loading.value = true;
  try {
    const params = {
      page: pagination.current,
      size: pagination.pageSize,
      algorithm_id: algorithmId.value ? Number(algorithmId.value) : undefined,
      algorithm_name: searchForm.algorithm_name || undefined,
      status: searchForm.status || undefined,
      start_date: searchForm.dateRange?.[0]?.format('YYYY-MM-DD') || undefined,
      end_date: searchForm.dateRange?.[1]?.format('YYYY-MM-DD') || undefined
    };

    const res = await executionApi.getHistory(Number(algorithmId.value));

    executionHistory.value = res;
    pagination.total = res.length;

    // 更新统计信息
    updateStatistics(res);
  } catch (error) {
    message.error('获取执行历史失败');
  } finally {
    loading.value = false;
  }
};

// 更新统计信息
const updateStatistics = (data: AlgorithmResult[]) => {
  statistics.total = pagination.total;
  statistics.completed = data.filter((item) => item.status === 'completed').length;
  statistics.failed = data.filter((item) => item.status === 'failed').length;
  statistics.running = data.filter((item) => item.status === 'running').length;
};

// 搜索处理
const handleSearch = () => {
  pagination.current = 1;
  fetchExecutionHistory();
};

// 重置搜索
const handleReset = () => {
  searchForm.algorithm_name = '';
  searchForm.status = '';
  searchForm.dateRange = null;
  pagination.current = 1;
  fetchExecutionHistory();
};

// 表格分页变化
const handleTableChange = (pag: any) => {
  pagination.current = pag.current;
  pagination.pageSize = pag.pageSize;
  fetchExecutionHistory();
};

// 刷新数据
const refreshData = () => {
  fetchExecutionHistory();
};

// 显示参数详情
const showParameter = (parameter: Record<string, any>) => {
  parameterJson.value = parameter;
  parameterVisible.value = true;
};

// 返回上一页
const goBack = () => {
  router.go(-1);
};

// 显示结果详情
const showResultDetail = (detail: Record<string, any>) => {
  resultJson.value = detail;
  resultVisible.value = true;

  // 等待DOM更新后绘制图表
  nextTick(() => {
    if (resultJson.value) {
      drawConfusionMatrix();
      drawTrainingCurve();
      drawROCCurve();
    }
  });
};

// 显示错误详情
const showErrorDetail = (error: string) => {
  selectedError.value = error;
  errorDetailVisible.value = true;
};

// 获取状态颜色
const getStatusColor = (status: 'pending' | 'running' | 'completed' | 'failed') => {
  const colors = {
    pending: 'orange',
    running: 'blue',
    completed: 'green',
    failed: 'red'
  } as const;
  return colors[status] || 'default';
};

// 获取状态文本
const getStatusText = (status: 'pending' | 'running' | 'completed' | 'failed') => {
  const texts = {
    pending: '等待执行',
    running: '执行中',
    completed: '已完成',
    failed: '执行失败'
  };
  return texts[status] || status;
};

// 计算执行时长
const getDuration = (startTime: string, endTime: string) => {
  const start = new Date(startTime);
  const end = new Date(endTime);
  const diff = end.getTime() - start.getTime();

  const seconds = Math.floor(diff / 1000);
  const minutes = Math.floor(seconds / 60);
  const hours = Math.floor(minutes / 60);

  if (hours > 0) {
    return `${hours}h ${minutes % 60}m`;
  } else if (minutes > 0) {
    return `${minutes}m ${seconds % 60}s`;
  } else {
    return `${seconds}s`;
  }
};

// 格式化指标数值
const formatMetric = (value: number | undefined) => {
  if (value === undefined || value === null) return '-';
  return (value * 100).toFixed(2) + '%';
};

// 格式化分类报告
const formatClassificationReport = (report: any) => {
  if (!report) return '';
  if (typeof report === 'string') return report;
  return JSON.stringify(report, null, 2);
};

// 绘制混淆矩阵
const drawConfusionMatrix = () => {
  if (!confusionMatrixRef.value || !resultJson.value?.evaluation_results?.metrics?.confusion_matrix) return;

  const chart = echarts.init(confusionMatrixRef.value);
  const confusionMatrix = resultJson.value.evaluation_results.metrics.confusion_matrix;
  const classCount = confusionMatrix.length;
  const labels = Array.from({ length: classCount }, (_, i) => `Class ${i}`);

  const data = [];
  for (let i = 0; i < confusionMatrix.length; i++) {
    for (let j = 0; j < confusionMatrix[i].length; j++) {
      data.push([j, i, confusionMatrix[i][j]]);
    }
  }

  const option = {
    title: {
      text: '混淆矩阵',
      left: 'center',
      textStyle: { fontSize: 16, fontWeight: 'bold' },
      top: 10
    },
    tooltip: {
      position: 'top',
      backgroundColor: 'rgba(0, 0, 0, 0.8)',
      borderColor: 'transparent',
      textStyle: { color: '#fff' },
      formatter: (params: any) => {
        const [x, y, value] = params.data;
        return `预测: ${labels[x]}<br/>实际: ${labels[y]}<br/>数量: ${value}`;
      }
    },
    grid: {
      height: '65%',
      top: '15%',
      left: '10%',
      right: '10%',
      bottom: '15%'
    },
    xAxis: {
      type: 'category',
      data: labels,
      splitArea: { show: true },
      axisLabel: {
        rotate: 45,
        fontSize: 11,
        color: '#666'
      },
      axisLine: { show: false },
      axisTick: { show: false }
    },
    yAxis: {
      type: 'category',
      data: labels,
      splitArea: { show: true },
      axisLabel: {
        fontSize: 11,
        color: '#666'
      },
      axisLine: { show: false },
      axisTick: { show: false }
    },
    visualMap: {
      min: 0,
      max: Math.max(...confusionMatrix.flat()),
      calculable: false,
      orient: 'horizontal',
      left: 'center',
      bottom: 5,
      itemWidth: 15,
      itemHeight: 150,
      textStyle: { fontSize: 11 },
      inRange: {
        color: ['#f0f9ff', '#0ea5e9', '#dc2626']
      }
    },
    series: [
      {
        name: '混淆矩阵',
        type: 'heatmap',
        data: data,
        label: {
          show: true,
          color: '#000',
          fontSize: 10,
          fontWeight: 'bold'
        },
        emphasis: {
          itemStyle: {
            shadowBlur: 10,
            shadowColor: 'rgba(0, 0, 0, 0.3)'
          }
        },
        itemStyle: {
          borderColor: '#fff',
          borderWidth: 1
        }
      }
    ]
  };

  chart.setOption(option);

  // 响应式调整
  window.addEventListener('resize', () => {
    chart.resize();
  });
};

// 绘制训练曲线
const drawTrainingCurve = () => {
  if (!trainingCurveRef.value || !resultJson.value?.evaluation_results?.training_history) return;

  const chart = echarts.init(trainingCurveRef.value);
  const history = resultJson.value.evaluation_results.training_history;

  const epochs = Array.from({ length: history.train_loss?.length || 0 }, (_, i) => i + 1);

  const option = {
    title: {
      text: '训练曲线',
      left: 'center',
      textStyle: { fontSize: 16, fontWeight: 'bold' },
      top: 10
    },
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(0, 0, 0, 0.8)',
      borderColor: 'transparent',
      textStyle: { color: '#fff' },
      axisPointer: {
        type: 'cross',
        crossStyle: { color: '#999' }
      }
    },
    legend: {
      data: ['训练损失', '验证损失', '训练准确率', '验证准确率'],
      top: '8%',
      textStyle: { fontSize: 12 }
    },
    grid: {
      left: '8%',
      right: '8%',
      bottom: '15%',
      top: '25%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: epochs,
      name: 'Epoch',
      nameTextStyle: { fontSize: 12 },
      axisLabel: { fontSize: 11 },
      axisLine: { lineStyle: { color: '#ddd' } }
    },
    yAxis: [
      {
        type: 'value',
        name: 'Loss',
        position: 'left',
        nameTextStyle: { fontSize: 12 },
        axisLabel: {
          formatter: '{value}',
          fontSize: 11
        },
        axisLine: { lineStyle: { color: '#ddd' } },
        splitLine: { lineStyle: { color: '#f0f0f0' } }
      },
      {
        type: 'value',
        name: 'Accuracy (%)',
        position: 'right',
        nameTextStyle: { fontSize: 12 },
        axisLabel: {
          formatter: '{value}%',
          fontSize: 11
        },
        axisLine: { lineStyle: { color: '#ddd' } },
        splitLine: { show: false },
        max: 100
      }
    ],
    series: [
      {
        name: '训练损失',
        type: 'line',
        yAxisIndex: 0,
        data: history.train_loss || [],
        smooth: true,
        lineStyle: { color: '#ef4444', width: 2 },
        symbol: 'circle',
        symbolSize: 4,
        itemStyle: { color: '#ef4444' }
      },
      {
        name: '验证损失',
        type: 'line',
        yAxisIndex: 0,
        data: history.val_loss || [],
        smooth: true,
        lineStyle: { color: '#f97316', width: 2 },
        symbol: 'circle',
        symbolSize: 4,
        itemStyle: { color: '#f97316' }
      },
      {
        name: '训练准确率',
        type: 'line',
        yAxisIndex: 1,
        data: history.train_accuracy || [],
        smooth: true,
        lineStyle: { color: '#22c55e', width: 2 },
        symbol: 'circle',
        symbolSize: 4,
        itemStyle: { color: '#22c55e' }
      },
      {
        name: '验证准确率',
        type: 'line',
        yAxisIndex: 1,
        data: history.val_accuracy || [],
        smooth: true,
        lineStyle: { color: '#3b82f6', width: 2 },
        symbol: 'circle',
        symbolSize: 4,
        itemStyle: { color: '#3b82f6' }
      }
    ]
  };

  chart.setOption(option);

  // 响应式调整
  window.addEventListener('resize', () => {
    chart.resize();
  });
};

// 绘制ROC曲线
const drawROCCurve = () => {
  if (!rocCurveRef.value || !resultJson.value?.evaluation_results?.metrics?.roc_curves) return;

  const chart = echarts.init(rocCurveRef.value);
  const rocCurves = resultJson.value.evaluation_results.metrics.roc_curves;

  const series: any[] = [];
  const colors = ['#ff6b6b', '#4ecdc4', '#45b7d1', '#96ceb4', '#ffeaa7', '#dda0dd', '#98d8c8', '#f7dc6f', '#bb8fce', '#85c1e9'];

  Object.keys(rocCurves).forEach((className, index) => {
    const curve = rocCurves[className];
    if (curve.fpr && curve.tpr) {
      const data = curve.fpr.map((fpr: number, i: number) => [fpr, curve.tpr[i]]);
      series.push({
        name: className.replace('class_', 'Class '),
        type: 'line',
        data: data,
        smooth: true,
        lineStyle: { color: colors[index % colors.length] },
        symbol: 'none'
      });
    }
  });

  const option = {
    title: {
      text: 'ROC曲线',
      left: 'center',
      textStyle: { fontSize: 14 }
    },
    tooltip: {
      trigger: 'item',
      formatter: (params: any) => {
        return `${params.seriesName}<br/>FPR: ${params.data[0].toFixed(4)}<br/>TPR: ${params.data[1].toFixed(4)}`;
      }
    },
    legend: {
      data: series.map((s) => s.name),
      top: '10%',
      type: 'scroll'
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      top: '20%',
      containLabel: true
    },
    xAxis: {
      type: 'value',
      name: 'False Positive Rate',
      min: 0,
      max: 1,
      axisLabel: {
        formatter: '{value}'
      }
    },
    yAxis: {
      type: 'value',
      name: 'True Positive Rate',
      min: 0,
      max: 1,
      axisLabel: {
        formatter: '{value}'
      }
    },
    series: [
      // 对角线
      {
        name: 'Random',
        type: 'line',
        data: [
          [0, 0],
          [1, 1]
        ],
        lineStyle: { color: '#ccc', type: 'dashed' },
        symbol: 'none'
      },
      ...series
    ]
  };

  chart.setOption(option);

  // 响应式调整
  window.addEventListener('resize', () => {
    chart.resize();
  });
};

// 格式化时间戳
const formatTimestamp = (timestamp: string) => {
  try {
    return new Date(timestamp).toLocaleString('zh-CN');
  } catch {
    return timestamp;
  }
};

// 格式化JSON
const formatJson = (json: Record<string, any> | null) => {
  if (!json) return '';
  return JSON.stringify(json, null, 2);
};

// WebSocket 连接
onMounted(() => {
  fetchExecutionHistory();
  wsService.connect('algorithm');
  wsService.onMessage((data) => {
    if (data.type === 'algorithm_update') {
      fetchExecutionHistory();
    }
  });
});

// 组件卸载时断开连接
import { onUnmounted } from 'vue';
onUnmounted(() => {
  wsService.disconnect();
});
</script>

<style scoped>
.ant-card {
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.ant-table-thead > tr > th {
  background-color: #fafafa;
}

pre {
  white-space: pre-wrap;
  word-wrap: break-word;
}
</style>
