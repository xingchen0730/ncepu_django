<template>
  <div class="p-6">
    <a-card>
      <template #title>数据文件管理</template>
      <template #extra>
        <a-upload :customRequest="handleUpload" :showUploadList="false" accept=".zip,.mat">
          <a-button type="primary"> <upload-outlined /> 上传文件 </a-button>
        </a-upload>
      </template>

      <a-table :columns="columns" :data-source="dataFiles" :loading="loading">
        <template #bodyCell="{ column, record }">
          <template v-if="column.key === 'action'">
            <a-space>
              <a-button type="link" @click="showDetailModal(record)">维护详情</a-button>
              <a-popconfirm title="确定要删除吗？" @confirm="handleDelete(record.id)">
                <a-button type="link" danger>删除</a-button>
              </a-popconfirm>
            </a-space>
          </template>
          <template v-else-if="column.key === 'file_size'">
            {{ formatFileSize(record.file_size) }}
          </template>
        </template>
      </a-table>
    </a-card>

    <!-- 详情维护弹窗 -->
    <a-modal v-model:open="detailModalVisible" title="维护详情" width="80%" @ok="handleDetailSave">
      <div class="mb-4">
        <p>文件路径: {{ currentFile?.file_path }}</p>
      </div>
      <div class="h-[600px] border border-gray-200">
        <MonacoEditor
          v-model:value="currentScript"
          :options="{
            language: 'python',
            theme: 'vs-dark',
            automaticLayout: true,
            minimap: { enabled: true },
            scrollBeyondLastLine: false
          }"
        />
      </div>
      <template #footer>
        <a-button key="cancel" @click="detailModalVisible = false">取消</a-button>
        <a-button key="save" type="primary" @click="handleDetailSave">保存</a-button>
      </template>
    </a-modal>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { message } from 'ant-design-vue';
import { UploadOutlined } from '@ant-design/icons-vue';
import { dataApi } from '@/api/data';
import type { DataFile } from '@/api/data';
import MonacoEditor from '@/components/MonacoEditor.vue';

const columns = [
  { title: '文件名', dataIndex: 'name', key: 'name' },
  { title: '文件类型', dataIndex: 'file_type', key: 'file_type' },
  { title: '文件大小', dataIndex: 'file_size', key: 'file_size' },
  { title: '文件路径', dataIndex: 'file_path', key: 'file_path' },
  { title: '描述', dataIndex: 'description', key: 'description' },
  { title: '上传时间', dataIndex: 'created_at', key: 'created_at' },
  { title: '操作', key: 'action' }
];

const dataFiles = ref<DataFile[]>([]);
const loading = ref(false);
const detailModalVisible = ref(false);
const currentFile = ref<DataFile | null>(null);
const currentScript = ref('');

const fetchData = async () => {
  loading.value = true;
  try {
    const res = await dataApi.getFiles();
    dataFiles.value = res.results;
  } catch (error) {
    message.error('获取数据文件失败');
  } finally {
    loading.value = false;
  }
};

const handleUpload = async ({ file, onSuccess, onError }: any) => {
  try {
    const formData = new FormData();
    const fileObj = file instanceof File ? file : file.originFileObj;
    formData.append('file', fileObj);
    await dataApi.uploadFile(formData);
    message.success('上传成功');
    fetchData();
    onSuccess();
  } catch (error) {
    console.error('上传失败:', error);
    message.error('上传失败');
    onError();
  }
};

const handleDelete = async (id: number) => {
  try {
    await dataApi.deleteFile(id);
    message.success('删除成功');
    fetchData();
  } catch (error) {
    message.error('删除失败');
  }
};

const formatFileSize = (size: number) => {
  if (size < 1024) return size + ' B';
  if (size < 1024 * 1024) return (size / 1024).toFixed(2) + ' KB';
  return (size / (1024 * 1024)).toFixed(2) + ' MB';
};

const showDetailModal = (record: DataFile) => {
  currentFile.value = record;
  currentScript.value = record.description || '';
  detailModalVisible.value = true;
};

const handleDetailSave = async () => {
  if (!currentFile.value) return;
  try {
    await dataApi.updateDetail(currentFile.value.id, currentScript.value);
    message.success('保存成功');
    detailModalVisible.value = false;
    fetchData();
  } catch (error) {
    message.error('保存失败');
  }
};

onMounted(() => {
  fetchData();
});
</script>
