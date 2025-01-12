<template>
  <a-layout class="h-screen">
    <Sidebar ref="sidebarRef" />

    <a-layout>
      <Header />

      <a-layout-content class="p-6 overflow-auto bg-gray-50">
        <div class="bg-white p-6 rounded-lg min-h-[calc(100vh-180px)]">
          <router-view></router-view>
        </div>
      </a-layout-content>
    </a-layout>
  </a-layout>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue';
import { message } from 'ant-design-vue';
import Sidebar from './components/Sidebar.vue';
import Header from './components/Header.vue';

const sidebarRef = ref();

// 全局错误处理
const handleGlobalError = (event: ErrorEvent) => {
  console.error('Global error:', event);
  const errorMessage = event.message || '服务发生了异常';
  message.error(errorMessage);
};

// Promise 错误处理
const handlePromiseRejection = (event: PromiseRejectionEvent) => {
  console.error('Unhandled promise rejection:', event);
  message.error('服务发生了异常');
};

// 生命周期钩子
onMounted(() => {
  window.addEventListener('error', handleGlobalError);
  window.addEventListener('unhandledrejection', handlePromiseRejection);
});

onUnmounted(() => {
  window.removeEventListener('error', handleGlobalError);
  window.removeEventListener('unhandledrejection', handlePromiseRejection);
});
</script>
