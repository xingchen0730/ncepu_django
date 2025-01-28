<template>
  <div class="p-6">
    <a-card>
      <template #title>数据文件管理</template>
      <template #extra>
        <a-upload :customRequest="handleUpload" :showUploadList="false" accept=".csv,.txt,.xlsx">
          <a-button type="primary"> <upload-outlined /> 上传文件 </a-button>
        </a-upload>
      </template>

      <a-table :columns="columns" :data-source="dataFiles" :loading="loading">
        <template #bodyCell="{ column, record }">
          <template v-if="column.key === 'action'">
            <a-space>
              <a-button type="link" @click="handleDownload(record)">下载</a-button>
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
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { message } from 'ant-design-vue';
import { UploadOutlined } from '@ant-design/icons-vue';
import { dataApi } from '@/api/data';

interface DataFile {
  id: number;
  name: string;
  file_path: string;
  file_size: number;
  file_type: string;
  description: string;
  created_at: string;
}

const columns = [
  { title: '文件名', dataIndex: 'name', key: 'name' },
  { title: '文件类型', dataIndex: 'file_type', key: 'file_type' },
  { title: '文件大小', dataIndex: 'file_size', key: 'file_size' },
  { title: '上传时间', dataIndex: 'created_at', key: 'created_at' },
  { title: '描述', dataIndex: 'description', key: 'description' },
  { title: '操作', key: 'action' }
];

const dataFiles = ref<DataFile[]>([]);
const loading = ref(false);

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
    formData.append('file', file);
    await dataApi.uploadFile(formData);
    message.success('上传成功');
    fetchData();
    onSuccess();
  } catch (error) {
    message.error('上传失败');
    onError();
  }
};

const handleDownload = async (record: DataFile) => {
  try {
    const response = await dataApi.downloadFile(record.id);
    const blob = new Blob([response.data]);
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = record.name;
    link.click();
    window.URL.revokeObjectURL(url);
  } catch (error) {
    message.error('下载失败');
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

onMounted(() => {
  fetchData();
});
</script>
