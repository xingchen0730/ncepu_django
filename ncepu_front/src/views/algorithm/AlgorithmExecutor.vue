<template>
  <div class="flex flex-col p-6 min-h-full">
    <!-- 搜索区域 -->
    <a-card class="mb-4">
      <a-form layout="inline" class="flex justify-between">
        <div>
          <a-form-item label="算法名称">
            <a-input v-model:value="searchForm.name" placeholder="请输入算法名称" allow-clear />
          </a-form-item>
        </div>
        <div>
          <a-form-item>
            <a-button type="primary" @click="handleSearch">搜索</a-button>
          </a-form-item>
        </div>
      </a-form>
    </a-card>

    <!-- 表格区域 -->
    <div class="flex-1 bg-white rounded-lg">
      <div class="flex justify-between items-center p-4 border-b border-gray-200">
        <span class="text-lg font-medium">算法列表</span>
      </div>
      <a-table :columns="columns" :data-source="algorithms" :pagination="pagination" @change="handleTableChange">
        <template #headerCell="{ column }">
          <span class="text-gray-700">{{ column.title }}</span>
        </template>
        <template #bodyCell="{ column, record }">
          <template v-if="column.key === 'status'">
            <a-tag :color="getStatusColor(record.status)" class="cursor-pointer" @click="showDetail($event, record)">
              {{ getStatusText(record.status) }}
            </a-tag>
          </template>
          <template v-if="column.key === 'action'">
            <a-space>
              <a-button type="primary" size="small" @click="showExecuteModal(record.algorithm_id)">执行</a-button>
              <a-button type="primary" size="small" @click="showHistoryModal(record.algorithm_id)">历史</a-button>
            </a-space>
          </template>
        </template>
      </a-table>
    </div>

    <!-- 执行弹窗 -->
    <a-modal v-model:open="modalVisible" title="算法执行" @ok="handleExecute" @cancel="handleCancel">
      <template #footer>
        <a-button key="cancel" @click="handleCancel">取消</a-button>
        <a-button key="execute" type="primary" :loading="executing" @click="handleExecute">执行</a-button>
      </template>
      <template v-if="selectedAlgorithmId">
        <a-form :model="parameterValues" layout="vertical">
          <a-form-item
            v-for="param in parameterValues"
            :key="param.name"
            :label="param.name"
            :name="param.name"
            :rules="[{ required: true, message: '请输入参数值' }]"
          >
            <template v-if="param.type === 'int' || param.type === 'float'">
              <a-input-number v-model:value="param.value" :placeholder="'请输入' + param.name" style="width: 100%" />
            </template>
            <template v-else>
              <a-input v-model:value="param.value" :placeholder="'请输入' + param.name" />
            </template>
          </a-form-item>
        </a-form>

        <!-- 执行日志 -->
        <div v-if="executionLogs.length" class="mt-4">
          <div class="mb-2 font-bold">执行日志:</div>
          <div class="overflow-y-auto p-2 h-48 bg-gray-50 rounded">
            <div v-for="(log, index) in executionLogs" :key="index" class="text-sm">{{ log }}</div>
          </div>
        </div>
      </template>
    </a-modal>

    <!-- 历史记录弹窗 -->
    <a-modal v-model:open="historyModalVisible" title="执行历史" width="800px" :footer="null" @cancel="handleHistoryCancel">
      <a-table :columns="historyColumns" :data-source="historyResults" :pagination="false" :scroll="{ x: 700 }" size="small">
        <template #bodyCell="{ column, record }">
          <template v-if="column.key === 'status'">
            <a-tag :color="getStatusColor(record.status)">
              {{ getStatusText(record.status) }}
            </a-tag>
          </template>
          <template v-else-if="column.key === 'parameter_value'">
            <a-button type="link" size="small" @click="showParameter(record.parameter_value)"> 查看参数 </a-button>
          </template>
          <template v-else-if="column.key === 'result_value'">
            <template v-if="record.status === 'completed'">
              <a-button type="link" size="small" @click="showResultDetail(record.result_value)"> 查看结果 </a-button>
            </template>
            <template v-else-if="record.status === 'failed'">
              <a-button type="link" size="small" @click="showErrorDetail(record.error_message)"> 查看结果 </a-button>
            </template>
            <template v-else>
              <a-button type="link" size="small"> 正在执行 </a-button>
            </template>
          </template>
        </template>
      </a-table>
    </a-modal>

    <!-- JSON参数详情 -->
    <a-modal v-model:open="parameterVisible" title="执行参数" width="800px" :footer="null">
      <pre class="overflow-auto p-4 max-h-96 bg-gray-50 rounded">{{ formatJson(parameterJson) }}</pre>
    </a-modal>

    <!-- 执行结果 -->
    <a-modal v-model:open="resultVisible" title="执行结果" :footer="null" width="800px">
      <pre class="overflow-auto p-4 max-h-96 bg-gray-50 rounded">{{ resultJson }}</pre>
    </a-modal>

    <!-- 错误详情弹窗 -->
    <a-modal v-model:open="errorDetailVisible" title="错误详情" :footer="null" width="800px">
      <pre class="text-red-500 whitespace-pre-wrap">{{ selectedError }}</pre>
    </a-modal>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, onUnmounted } from 'vue';
import { message } from 'ant-design-vue';
import type { AlgorithmResult } from '@/types/algorithm';
import algorithmApi from '@/api/algorithm';
import executionApi from '@/api/execution';
import { wsService } from '@/utils/websocket';

const pagination = reactive({
  current: 1,
  pageSize: 10,
  total: 0
});

const columns = [
  { title: '算法名称', dataIndex: 'algorithm_name', key: 'algorithm_name' },
  { title: '状态', key: 'status', dataIndex: 'status' },
  { title: '开始时间', dataIndex: 'started_at', key: 'started_at' },
  { title: '完成时间', dataIndex: 'completed_at', key: 'completed_at' },
  { title: '操作', key: 'action', width: 100 }
];

const algorithms = ref<AlgorithmResult[]>([]);
const loading = ref(false);
const modalVisible = ref(false);
const selectedAlgorithmId = ref<number | null>(null);
const executing = ref(false);
const parameterValues = ref<Record<string, any>>({});
const executionLogs = ref<string[]>([]);
const searchForm = ref({
  name: ''
});

// 历史记录相关状态
const historyModalVisible = ref(false);
const historyResults = ref<AlgorithmResult[]>([]);
const parameterVisible = ref(false);
const parameterJson = ref<Record<string, any> | null>(null);
const resultVisible = ref(false);
const resultJson = ref('');

const historyColumns = [
  { title: '执行时间', dataIndex: 'started_at', key: 'started_at' },
  { title: '完成时间', dataIndex: 'completed_at', key: 'completed_at' },
  { title: '状态', key: 'status', dataIndex: 'status', width: 100 },
  { title: '参数', key: 'parameter_value', dataIndex: 'parameter_value', width: 100, align: 'center' },
  { title: '结果', key: 'result_value', dataIndex: 'result_value', width: 100, align: 'center' }
];

const errorDetailVisible = ref(false);
const selectedError = ref('');

// 获取算法列表
const fetchAlgorithms = async () => {
  loading.value = true;
  try {
    const res = await executionApi.listWithLatestResult({
      page: pagination.current,
      size: pagination.pageSize,
      name: searchForm.value.name
    });
    algorithms.value = res.results;
    pagination.total = res.count;
  } catch (error) {
    message.error('获取算法列表失败');
  } finally {
    loading.value = false;
  }
};

// 显示执行弹窗
const showExecuteModal = (algorithm_id: number) => {
  selectedAlgorithmId.value = algorithm_id;
  algorithmApi.getData(algorithm_id).then((algorithm) => {
    parameterValues.value = [];
    executionLogs.value = [];

    // 设置默认参数值
    for (let key in algorithm.parameter_description) {
      const param = algorithm.parameter_description[key];
      parameterValues.value.push({
        name: key,
        value: param.default_value
      });
    }
    modalVisible.value = true;
  });
};

// 执行算法
const handleExecute = async () => {
  if (!selectedAlgorithmId.value) return;
  executing.value = true;
  try {
    // 将参数数组转换为map结构
    const params = parameterValues.value.reduce(
      (acc: Record<string, any>, curr: { name: string; value: any }) => {
        acc[curr.name] = curr.value;
        return acc;
      },
      {} as Record<string, any>
    );

    executionApi
      .run(selectedAlgorithmId.value, params)
      .then((_) => fetchAlgorithms())
      .then((_) => {
        message.success('算法开始执行');
        modalVisible.value = false;
      });
  } catch (error) {
    message.error('算法执行失败');
  } finally {
    executing.value = false;
  }
};

// 取消执行
const handleCancel = () => {
  modalVisible.value = false;
  executionLogs.value = [];
};

// 搜索处理
const handleSearch = () => {
  fetchAlgorithms();
};

const showDetail = (event: Event, record: AlgorithmResult) => {
  event.stopPropagation();
  if (record.status === 'failed' && record.error_message) {
    showErrorDetail(record.error_message);
  } else {
    showParameter(record.result_value);
  }
};

const handleTableChange = (pag: any) => {
  pagination.current = pag.current;
  pagination.pageSize = pag.pageSize;
  fetchAlgorithms();
};

// WebSocket 连接
onMounted(() => {
  fetchAlgorithms();
  wsService.connect('algorithm');
  wsService.onMessage((data) => {
    if (data.type === 'algorithm_update') {
      fetchAlgorithms();
    }
  });
});

onUnmounted(() => {
  wsService.disconnect();
});

const getStatusColor = (status: 'pending' | 'running' | 'completed' | 'failed') => {
  const colors = {
    pending: 'orange',
    running: 'blue',
    completed: 'green',
    failed: 'red'
  } as const;
  return colors[status] || 'default';
};

const getStatusText = (status: 'pending' | 'running' | 'completed' | 'failed') => {
  const texts = {
    pending: '等待执行',
    running: '执行中',
    completed: '已完成',
    failed: '执行失败'
  };
  return texts[status] || status;
};

// 显示历史记录弹窗
const showHistoryModal = async (algorithm_id: number) => {
  try {
    const res = await executionApi.getHistory(algorithm_id);
    historyResults.value = res;
    historyModalVisible.value = true;
  } catch (error) {
    message.error('获取历史记录失败');
  }
};

// 关闭历史记录弹窗
const handleHistoryCancel = () => {
  historyModalVisible.value = false;
  historyResults.value = [];
};

// 显示JSON详情
const showParameter = (parameter: Record<string, any>) => {
  parameterJson.value = parameter;
  parameterVisible.value = true;
};

const showResultDetail = (detail: Record<string, any>) => {
  resultJson.value = formatJson(detail);
  console.log(resultJson.value);
  resultVisible.value = true;
};

const showErrorDetail = (error: string) => {
  selectedError.value = error;
  console.log(selectedError.value);
  errorDetailVisible.value = true;
};

// 格式化JSON
const formatJson = (json: Record<string, any> | null) => {
  if (!json) return '';
  return JSON.stringify(json, null, 2);
};
</script>
