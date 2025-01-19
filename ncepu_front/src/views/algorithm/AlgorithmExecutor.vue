<template>
  <div class="flex flex-col min-h-full p-6">
    <!-- 搜索区域 -->
    <a-card class="mb-4">
      <a-form layout="inline" class="flex justify-between">
        <div>
          <a-form-item label="算法名称">
            <a-input v-model:value="searchForm.name" placeholder="请输入算法名称" allow-clear @change="handleSearch" />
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
      <a-table :columns="columns" :data-source="algorithms" :pagination="pagination" @change="handleTableChange">
        <template #headerCell="{ column }">
          <span class="font-medium text-gray-700">{{ column.title }}</span>
        </template>
        <template #bodyCell="{ column, record }">
          <template v-if="column.key === 'action'">
            <a-space>
              <a-button type="primary" size="small" @click="showExecuteModal(record)">执行</a-button>
            </a-space>
          </template>
        </template>
      </a-table>
    </div>

    <!-- 执行弹窗 -->
    <a-modal v-model:open="modalVisible" :title="`执行算法: ${selectedAlgorithm?.name || ''}`" @ok="handleExecute">
      <template v-if="selectedAlgorithm">
        <a-form :model="parameterValues" layout="vertical">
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
        </a-form>

        <!-- 执行日志 -->
        <div v-if="executionLogs.length" class="mt-4">
          <div class="mb-2 font-bold">执行日志:</div>
          <div class="h-48 p-2 overflow-y-auto rounded bg-gray-50">
            <div v-for="(log, index) in executionLogs" :key="index" class="text-sm">{{ log }}</div>
          </div>
        </div>
      </template>
    </a-modal>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, onUnmounted } from 'vue';
import { message } from 'ant-design-vue';
import type { Algorithm } from '@/types/algorithm';
import algorithmApi from '@/api/algorithm';
import executionApi from '@/api/execution';
import { wsService } from '@/utils/websocket';

const pagination = reactive({
  current: 1,
  pageSize: 10,
  total: 0
});

const columns = [
  { title: '算法名称', dataIndex: 'name', key: 'name' },
  { title: '描述', dataIndex: 'description', key: 'description' },
  { title: '更新时间', dataIndex: 'updated_at', key: 'updated_at' },
  { title: '操作', key: 'action', width: 100 }
];

const algorithms = ref<Algorithm[]>([]);
const loading = ref(false);
const modalVisible = ref(false);
const selectedAlgorithm = ref<Algorithm | null>(null);
const parameterValues = ref<Record<string, any>>({});
const executionLogs = ref<string[]>([]);
const searchForm = ref({
  name: ''
});

// 获取算法列表
const fetchAlgorithms = async () => {
  loading.value = true;
  try {
    const res = await algorithmApi.getPage({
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
const showExecuteModal = (algorithm: Algorithm) => {
  selectedAlgorithm.value = algorithm;
  parameterValues.value = {};
  executionLogs.value = [];
  // 设置默认参数值
  algorithm.parameter_json.forEach((param: any) => {
    parameterValues.value[param.name] = param.default_value || '';
  });
  modalVisible.value = true;
};

// 执行算法
const handleExecute = async () => {
  if (!selectedAlgorithm.value) return;

  try {
    await executionApi.dynamicRun(selectedAlgorithm.value.id!, parameterValues.value);
    message.success('算法执行成功');
  } catch (error) {
    message.error('算法执行失败');
  }
};

// 搜索处理
const handleSearch = () => {
  fetchAlgorithms();
};

const handleTableChange = (pag: any) => {
  pagination.current = pag.current;
  pagination.pageSize = pag.pageSize;
  fetchAlgorithms();
};

// WebSocket 连接
onMounted(() => {
  fetchAlgorithms();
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
</script>
