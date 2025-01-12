<template>
  <a-layout-header class="bg-white h-[60px] px-6 flex items-center justify-end shadow-sm">
    <a-dropdown 
      placement="bottomRight" 
      :trigger="['hover']"
      :getPopupContainer="(triggerNode: HTMLElement) => triggerNode.parentNode as HTMLElement"
      :overlayStyle="{
        transform: 'translateX(-6px)',
        minWidth: '120px',
        borderRadius: '6px',
        boxShadow: '0 2px 8px rgba(0,0,0,0.12)'
      }"
    >
      <div class="flex items-center cursor-pointer group">
        <div class="w-8 h-8 rounded-full bg-blue-500 flex items-center justify-center">
          <UserOutlined class="text-white text-base" />
        </div>
        <span class="ml-2 text-gray-700">Admin</span>
      </div>
      <template #overlay>
        <a-menu class="!p-0">
          <a-menu-item @click="handleLogout" class="hover:!bg-gray-50">
            <div class="flex items-center px-3 py-1.5">
              <LogoutOutlined class="text-gray-400" />
              <span class="ml-2.5 text-gray-600">退出登录</span>
            </div>
          </a-menu-item>
        </a-menu>
      </template>
    </a-dropdown>
  </a-layout-header>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router';
import { message } from 'ant-design-vue';
import { UserOutlined, LogoutOutlined } from '@ant-design/icons-vue';

const router = useRouter();

const handleLogout = () => {
  localStorage.removeItem('accessToken');
  localStorage.removeItem('refreshToken');
  message.success('已退出登录');
  router.push('/login');
};
</script> 