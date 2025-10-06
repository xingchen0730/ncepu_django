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
        <!-- <a-button @click="handleReload" :loading="reloading"> 加载算法 </a-button> -->
        <a-upload :customRequest="handleUpload" :showUploadList="false" accept=".zip">
          <a-button type="primary"> <upload-outlined /> 上传算法 </a-button>
        </a-upload>
      </div>
      <a-table :columns="columns" :data-source="algorithms" :pagination="pagination" @change="handleTableChange">
        <template #bodyCell="{ column, record }">
          <template v-if="column.key === 'action'">
            <a-space>
              <a-button type="primary" size="small" @click="handleView(record)">查看</a-button>
              <a-button type="primary" danger size="small" @click="handleDelete(record)">删除</a-button>
            </a-space>
          </template>
        </template>
      </a-table>
    </div>

    <!-- YAML 编辑弹窗 -->
    <a-modal v-model:open="parameterModalVisible" title="查看参数" width="80%">
      <div class="h-[600px] border border-gray-200">
        <MonacoEditor
          v-model:value="parameterContent"
          language="json"
          :options="{
            theme: 'vs-dark',
            automaticLayout: true,
            minimap: { enabled: true },
            scrollBeyondLastLine: false
          }"
        />
      </div>
    </a-modal>

    <!-- 删除确认弹窗 -->
    <a-modal v-model:visible="deleteModalVisible" title="删除确认" :closable="false">
      <template #footer>
        <a-button key="cancel" @click="handleDeleteCancel">取消</a-button>
        <a-button key="execute" type="primary" @click="handleDeleteConfirm"> 确认 </a-button>
      </template>
      <p>确定要删除该算法吗？</p>
      <p class="text-red-500">请确保目录 {{ algorithmToDelete?.library_location }} 下的算法文件已经删除</p>
    </a-modal>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue';
import { message } from 'ant-design-vue';
import type { Algorithm, Parameter, Graphics } from '@/types/algorithm';
import algorithmApi from '@/api/algorithm';
import MonacoEditor from '@/components/MonacoEditor.vue';

// 表格列定义
const columns = [
  { title: '算法名称', dataIndex: 'name', key: 'name' },
  { title: '位置', dataIndex: 'library_location', key: 'library_location' },
  { title: '运行环境', dataIndex: 'environment', key: 'environment' },
  { title: '入口函数', dataIndex: 'entry_point', key: 'entry_point' },
  { title: '描述', dataIndex: 'description', key: 'description' },
  { title: '操作', key: 'action' }
];

// 数据和状态
const algorithms = ref<Algorithm[]>([]);
const parameterModalVisible = ref(false);
const parameterContent = ref('');
const currentAlgorithm = ref<Algorithm | null>(null);
const deleteModalVisible = ref(false);
const algorithmToDelete = ref<Algorithm | null>(null);

// 分页参数
const pagination = reactive({
  current: 1,
  pageSize: 10,
  total: 0
});

const searchForm = ref({
  name: ''
});

const handleSearch = () => {
  pagination.current = 1;
  fetchData();
};

const handleUpload = async ({ file, onSuccess, onError }: any) => {
  try {
    const formData = new FormData();
    const fileObj = file instanceof File ? file : file.originFileObj;
    formData.append('file', fileObj);
    await algorithmApi.uploadFile(formData);
    message.success('上传成功');
    fetchData();
    onSuccess();
  } catch (error) {
    console.error('上传失败:', error);
    message.error('上传失败');
    onError();
  }
};

const fetchData = async () => {
  try {
    const res = await algorithmApi.getPage({
      page: pagination.current,
      size: pagination.pageSize,
      name: searchForm.value.name
    });
    algorithms.value = res.results;
    pagination.total = res.count;
  } catch (error) {
    message.error('获取数据失败');
  }
};

const handleView = async (record: Algorithm) => {
  try {
    currentAlgorithm.value = record;
    const res = await algorithmApi.getParameters(record.id!);
    // parameterContent.value = JSON.stringify(res.content);
    parameterContent.value = JSON.stringify(res.content, null, 2);
    parameterModalVisible.value = true;
  } catch (error) {
    message.error('获取 YAML 内容失败');
  }
};

const handleDelete = async (record: Algorithm) => {
  algorithmToDelete.value = record;
  deleteModalVisible.value = true;
};

const handleDeleteConfirm = async () => {
  try {
    if (!algorithmToDelete.value) return;
    await algorithmApi.deleteData(algorithmToDelete.value.id!);
    message.success('删除成功');
    fetchData();
    deleteModalVisible.value = false;
  } catch (error) {
    message.error('删除失败');
  }
};

const handleDeleteCancel = () => {
  deleteModalVisible.value = false;
  algorithmToDelete.value = null;
};

// 处理分页变化
const handleTableChange = (pag: any) => {
  pagination.current = pag.current;
  pagination.pageSize = pag.pageSize;
  fetchData();
};

// 初始化
fetchData();
</script>
