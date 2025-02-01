<template>
  <div class="flex flex-col min-h-full p-6">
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
      <div class="flex items-center justify-between p-4 border-b border-gray-200">
        <span class="text-lg font-medium">算法列表</span>
        <a-button @click="handleReload" :loading="reloading"> 加载算法 </a-button>
      </div>
      <a-table :columns="columns" :data-source="algorithms" :pagination="pagination" @change="handleTableChange">
        <template #bodyCell="{ column, record }">
          <template v-if="column.key === 'action'">
            <a-space>
              <a-button type="primary" size="small" @click="handleView(record)">维护</a-button>
              <a-button type="primary" danger size="small" @click="handleDelete(record)">删除</a-button>
            </a-space>
          </template>
        </template>
      </a-table>
    </div>

    <!-- 弹窗表单 -->
    <a-modal v-model:open="modalVisible" title="算法维护" width="80%" :footer="null" @cancel="handleCancel">
      <a-form ref="formRef" :model="formData" :rules="rules" layout="vertical" @finish="handleSubmit">
        <!-- 基本信息 -->
        <a-form-item label="名称" name="name">
          <a-input v-model:value="formData.name" placeholder="请输入名称" />
        </a-form-item>

        <a-form-item label="算法位置" name="library_location">
          <a-input v-model:value="formData.library_location" placeholder="请输入算法位置" />
        </a-form-item>

        <a-form-item label="运行环境" name="environment">
          <a-input v-model:value="formData.environment" placeholder="请输入运行环境" />
        </a-form-item>

        <a-form-item label="入口函数" name="entry_point">
          <a-input v-model:value="formData.entry_point" placeholder="请输入入口函数" />
        </a-form-item>

        <a-form-item label="算法描述" name="description">
          <a-textarea v-model:value="formData.description" placeholder="请输入算法描述" />
        </a-form-item>

        <!-- 参数管理 -->
        <div class="mb-4">
          <div class="flex items-center justify-between mb-2">
            <span class="font-medium">参数管理</span>
            <a-button type="primary" size="small" @click="addParameter">添加参数</a-button>
          </div>
          <a-table :columns="parameterColumns" :data-source="formData.parameter_description" :pagination="false">
            <template #bodyCell="{ column, record, index }">
              <template v-if="column.key === 'name'">
                <a-input v-model:value="record.name" placeholder="参数名称" />
              </template>
              <template v-if="column.key === 'type'">
                <a-select v-model:value="record.type" style="width: 100%">
                  <a-select-option value="int">整数</a-select-option>
                  <a-select-option value="float">浮点数</a-select-option>
                  <a-select-option value="string">字符串</a-select-option>
                </a-select>
              </template>
              <template v-if="column.key === 'default_value'">
                <a-input v-model:value="record.default_value" placeholder="默认值" />
              </template>
              <template v-if="column.key === 'description'">
                <a-input v-model:value="record.description" placeholder="参数描述" />
              </template>
              <template v-if="column.key === 'action'">
                <a-button type="link" danger @click="removeParameter(index)">删除</a-button>
              </template>
            </template>
          </a-table>
        </div>

        <!-- 图形管理 -->
        <div class="mb-4">
          <div class="flex items-center justify-between mb-2">
            <span class="font-medium">图形管理</span>
            <a-button type="primary" size="small" @click="addGraphics">添加图形</a-button>
          </div>
          <a-table :columns="graphicsColumns" :data-source="formData.result_description" :pagination="false">
            <template #bodyCell="{ column, record, index }">
              <template v-if="column.key === 'code'">
                <a-input v-model:value="record.code" placeholder="图形编码" />
              </template>
              <template v-if="column.key === 'name'">
                <a-input v-model:value="record.name" placeholder="图形名称" />
              </template>
              <template v-if="column.key === 'type'">
                <a-select v-model:value="record.type" style="width: 100%">
                  <a-select-option value="line">折线图</a-select-option>
                </a-select>
              </template>
              <template v-if="column.key === 'description'">
                <a-input v-model:value="record.description" placeholder="图形描述" />
              </template>
              <template v-if="column.key === 'action'">
                <a-button type="link" danger @click="removeGraphics(index)">删除</a-button>
              </template>
            </template>
          </a-table>
        </div>

        <div class="text-right">
          <a-button type="primary" html-type="submit">保存</a-button>
        </div>
      </a-form>
    </a-modal>

    <!-- YAML 编辑弹窗 -->
    <a-modal v-model:open="yamlModalVisible" title="编辑 YAML" width="80%" @ok="handleYamlSave">
      <div class="h-[600px] border border-gray-200">
        <MonacoEditor
          v-model:value="yamlContent"
          language="yaml"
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
import { ReloadOutlined } from '@ant-design/icons-vue';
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

const parameterColumns = [
  { title: '参数名称', dataIndex: 'name', key: 'name' },
  { title: '类型', dataIndex: 'type', key: 'type' },
  { title: '默认值', dataIndex: 'default_value', key: 'default_value' },
  { title: '描述', dataIndex: 'description', key: 'description' },
  { title: '操作', key: 'action' }
];

const graphicsColumns = [
  { title: '图形编码', key: 'code' },
  { title: '图形名称', key: 'name' },
  { title: '图形类型', key: 'type' },
  { title: '图形描述', key: 'description' },
  { title: '操作', key: 'action' }
];

// 数据和状态
const algorithms = ref<Algorithm[]>([]);
const modalVisible = ref(false);
const formRef = ref();
const yamlModalVisible = ref(false);
const yamlContent = ref('');
const currentAlgorithm = ref<Algorithm | null>(null);
const deleteModalVisible = ref(false);
const algorithmToDelete = ref<Algorithm | null>(null);

// 表单数据
const defaultParameter: Parameter = { name: '', type: 'int', default_value: '', description: '' };
const defaultGraphics: Graphics = { code: '', name: '', type: 'line', description: '' };

const formData = reactive<Algorithm>({
  name: '',
  library_location: '',
  environment: '',
  entry_point: '',
  description: '',
  parameter_description: [],
  result_description: []
});

// 表单验证规则
const rules = {
  name: [
    { required: true, message: '请输入名称' },
    { min: 2, max: 50, message: '名字长度2-50个字符' }
  ],
  library_location: [{ required: true, message: '请输入算法位置' }],
  environment: [{ required: true, message: '请输入运行环境' }],
  entry_point: [{ required: true, message: '请输入入口函数' }]
};

// 分页参数
const pagination = reactive({
  current: 1,
  pageSize: 10,
  total: 0
});

const searchForm = ref({
  name: ''
});

const reloading = ref(false);

const handleSearch = () => {
  pagination.current = 1;
  fetchData();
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
    const res = await algorithmApi.getYaml(record.id!);
    yamlContent.value = res.content;
    yamlModalVisible.value = true;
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

const handleSubmit = async (values: Algorithm) => {
  try {
    if (values.id) {
      await algorithmApi.updateData(values.id, values);
    } else {
      await algorithmApi.addData(values);
    }
    message.success('保存成功');
    modalVisible.value = false;
    fetchData();
  } catch (error) {
    message.error('保存失败');
  }
};

const handleCancel = () => {
  modalVisible.value = false;
};

const addParameter = () => {
  formData.parameter_description.push({ ...defaultParameter });
};

const removeParameter = (index: number) => {
  formData.parameter_description.splice(index, 1);
};

const addGraphics = () => {
  formData.result_description.push({ ...defaultGraphics });
};

const removeGraphics = (index: number) => {
  formData.result_description.splice(index, 1);
};

// 处理分页变化
const handleTableChange = (pag: any) => {
  pagination.current = pag.current;
  pagination.pageSize = pag.pageSize;
  fetchData();
};

const handleReload = async () => {
  reloading.value = true;
  try {
    await algorithmApi.reload();
    message.success('算法加载成功');
    fetchData(); // 刷新表格数据
  } catch (error) {
    message.error('算法加载失败');
  } finally {
    reloading.value = false;
  }
};

const handleYamlSave = async () => {
  if (!currentAlgorithm.value) return;
  try {
    await algorithmApi.updateYaml(currentAlgorithm.value.id!, yamlContent.value);
    message.success('更新成功');
    yamlModalVisible.value = false;
    fetchData();
  } catch (error: any) {
    message.error(error.response?.data?.error || '更新失败');
  }
};

// 初始化
fetchData();
</script>
