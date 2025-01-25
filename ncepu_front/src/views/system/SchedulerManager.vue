<template>
  <div class="flex flex-col min-h-full p-6">
    <!-- 全局控制 -->
    <a-card class="mb-4">
      <div class="flex items-center justify-between">
        <div class="flex items-center">
          <span class="mr-4 text-lg font-medium">调度器状态</span>
          <a-tag :color="schedulerRunning ? 'success' : 'error'">
            {{ schedulerRunning ? '运行中' : '已停止' }}
          </a-tag>
        </div>
        <a-space>
          <a-button type="primary" @click="handleStart" :loading="loading" :disabled="schedulerRunning"> 启动调度器 </a-button>
          <a-button type="primary" danger @click="handleShutdown" :loading="loading" :disabled="!schedulerRunning">
            关闭调度器
          </a-button>
        </a-space>
      </div>
    </a-card>

    <!-- 任务列表 -->
    <a-card class="flex-1">
      <template #title>定时任务列表</template>
      <a-table :columns="columns" :data-source="jobs" :pagination="false">
        <template #bodyCell="{ column, record }">
          <template v-if="column.key === 'action'">
            <a-space>
              <a-button type="primary" size="small" :disabled="!record.running" @click="handlePauseJob(record)"> 暂停 </a-button>
              <a-button type="primary" size="small" :disabled="record.running" @click="handleResumeJob(record)"> 恢复 </a-button>
            </a-space>
          </template>
          <template v-else-if="column.key === 'status'">
            <a-tag :color="record.running ? 'success' : 'error'">
              {{ record.running ? '运行中' : '已暂停' }}
            </a-tag>
          </template>
        </template>
      </a-table>
    </a-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue';
import { message } from 'ant-design-vue';
import type { Job } from '@/types/scheduler';
import schedulerApi from '@/api/scheduler';
import { wsService } from '@/utils/websocket';

const columns = [
  { title: '任务ID', dataIndex: 'id', key: 'id', width: 200 },
  { title: '任务名称', dataIndex: 'name', key: 'name', width: 150 },
  { title: '执行函数', dataIndex: 'func', key: 'func', width: 150 },
  { title: '触发器', dataIndex: 'trigger', key: 'trigger', width: 200, ellipsis: true, tooltip: true },
  { title: '下次执行时间', dataIndex: 'next_run_time', key: 'next_run_time', width: 180 },
  { title: '状态', key: 'status', width: 100 },
  { title: '操作', key: 'action', width: 150, fixed: 'right' }
];

const jobs = ref<Job[]>([]);
const loading = ref(false);
const schedulerRunning = ref(false);

const fetchJobs = async () => {
  try {
    const data = await schedulerApi.getJobs();
    jobs.value = data.jobs;
    schedulerRunning.value = data.scheduler_running;
  } catch (error) {
    message.error('获取任务列表失败');
  }
};

const handleStart = async () => {
  loading.value = true;
  try {
    await schedulerApi.start();
    message.success('调度器已启动');
    fetchJobs();
  } catch (error) {
    message.error('启动调度器失败');
  } finally {
    loading.value = false;
  }
};

const handleShutdown = async () => {
  loading.value = true;
  try {
    await schedulerApi.shutdown();
    message.success('调度器已关闭');
    fetchJobs();
  } catch (error) {
    message.error('关闭调度器失败');
  } finally {
    loading.value = false;
  }
};

const handlePauseJob = async (record: Job) => {
  try {
    await schedulerApi.pauseJob(record.id);
    message.success('任务已暂停');
    fetchJobs();
  } catch (error) {
    message.error('暂停任务失败');
  }
};

const handleResumeJob = async (record: Job) => {
  try {
    await schedulerApi.resumeJob(record.id);
    message.success('任务已恢复');
    fetchJobs();
  } catch (error) {
    message.error('恢复任务失败');
  }
};

onMounted(() => {
  fetchJobs();
  // 连接WebSocket
  wsService.connect('scheduler');
  wsService.onMessage((data) => {
    console.log(data);
    if (data.type === 'job_update') {
      // 收到任务状态更新时刷新列表
      fetchJobs();
    }
  });
});

onUnmounted(() => {
  wsService.disconnect();
});
</script>
