<template>
  <div class="p-6">
    <a-card class="mb-6">
      <template #title>系统概览</template>
      <p class="mb-4 text-lg">欢迎使用 NCEPU 算法执行平台</p>
      <p class="text-gray-600">本系统提供算法管理、数据处理、结果分析等功能，帮助您高效地进行算法实验和研究。</p>
    </a-card>

    <div class="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
      <a-card v-for="feature in features" :key="feature.title">
        <template #title>
          <div class="flex items-center">
            <component :is="feature.icon" class="mr-2" />
            {{ feature.title }}
          </div>
        </template>
        <p class="text-gray-600">{{ feature.description }}</p>
      </a-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import {
  DatabaseOutlined,
  ExperimentOutlined,
  LineChartOutlined,
  PlayCircleOutlined,
  SettingOutlined
} from '@ant-design/icons-vue';

const features = [
  {
    title: '数据管理',
    icon: DatabaseOutlined,
    description: '支持数据文件的上传、管理和预处理，确保算法输入数据的规范性和可用性。'
  },
  {
    title: '算法管理',
    icon: ExperimentOutlined,
    description: '提供算法的添加、编辑和删除功能，支持多种算法的统一管理和版本控制。'
  },
  {
    title: '算法执行',
    icon: PlayCircleOutlined,
    description: '可视化的算法参数配置界面，支持实时执行监控和日志查看。'
  },
  {
    title: '结果对比',
    icon: LineChartOutlined,
    description: '直观的结果展示和对比分析功能，支持多种图表可视化方式。'
  },
  {
    title: '系统配置',
    icon: SettingOutlined,
    description: '灵活的系统参数配置，包括算法目录、数据目录等核心设置的管理。'
  }
];
</script>
