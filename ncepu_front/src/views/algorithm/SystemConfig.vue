<template>
  <div class="p-6">
    <a-card>
      <template #title>系统配置</template>
      <template #extra>
        <a-button type="primary" @click="showModal()">新增配置</a-button>
      </template>

      <a-table :columns="columns" :data-source="configs" :loading="loading" row-key="id">
        <template #bodyCell="{ column, record }">
          <template v-if="column.key === 'action'">
            <a-space>
              <a @click="showModal(record)">编辑</a>
              <a-popconfirm title="确定要删除吗？" @confirm="handleDelete(record.id)">
                <a class="text-red-500">删除</a>
              </a-popconfirm>
            </a-space>
          </template>
        </template>
      </a-table>
    </a-card>

    <a-modal v-model:open="modalVisible" :title="currentConfig ? '编辑配置' : '新增配置'" @ok="handleSubmit">
      <a-form :model="form" :label-col="{ span: 6 }" :wrapper-col="{ span: 16 }">
        <a-form-item label="配置键" name="key" :rules="[{ required: true }]">
          <a-input v-model:value="form.key" :disabled="!!currentConfig" />
        </a-form-item>
        <a-form-item label="配置值" name="value" :rules="[{ required: true }]">
          <a-input v-model:value="form.value" />
        </a-form-item>
        <a-form-item label="描述" name="description">
          <a-textarea v-model:value="form.description" />
        </a-form-item>
      </a-form>
    </a-modal>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { message } from 'ant-design-vue';
import type { SystemConfig } from '@/api/config';
import { configApi } from '@/api/config';

const columns = [
  { title: '配置键', dataIndex: 'key', key: 'key' },
  { title: '配置值', dataIndex: 'value', key: 'value' },
  { title: '描述', dataIndex: 'description', key: 'description' },
  { title: '更新时间', dataIndex: 'updated_at', key: 'updated_at' },
  { title: '操作', key: 'action' }
];

const configs = ref<SystemConfig[]>([]);
const loading = ref(false);
const modalVisible = ref(false);
const currentConfig = ref<SystemConfig | null>(null);
const form = ref({
  key: '',
  value: '',
  description: ''
});

const fetchConfigs = async () => {
  loading.value = true;
  try {
    const res = await configApi.getConfigs();
    configs.value = res.results;
  } catch (error) {
    message.error('获取配置列表失败');
  } finally {
    loading.value = false;
  }
};

const showModal = (config?: SystemConfig) => {
  currentConfig.value = config || null;
  if (config) {
    form.value = { ...config };
  } else {
    form.value = { key: '', value: '', description: '' };
  }
  modalVisible.value = true;
};

const handleSubmit = async () => {
  try {
    if (currentConfig.value) {
      await configApi.updateConfig(currentConfig.value.id, form.value);
      message.success('更新成功');
    } else {
      await configApi.createConfig(form.value);
      message.success('创建成功');
    }
    modalVisible.value = false;
    fetchConfigs();
  } catch (error) {
    message.error('操作失败');
  }
};

const handleDelete = async (id: number) => {
  try {
    await configApi.deleteConfig(id);
    message.success('删除成功');
    fetchConfigs();
  } catch (error) {
    message.error('删除失败');
  }
};

onMounted(() => {
  fetchConfigs();
});
</script>
