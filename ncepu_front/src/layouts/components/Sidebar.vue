<template>
  <a-layout-sider
    v-model:collapsed="collapsed"
    collapsible
    class="relative h-full overflow-y-auto transition-all duration-300"
    width="240"
    :trigger="null"
  >
    <div class="logo-container">
      <img src="@assets/logo.svg" :class="['logo', { collapsed: collapsed }]" alt="logo" />
    </div>

    <a-menu v-model:selectedKeys="selectedKeys" theme="dark" mode="inline" class="border-r-0 min-h-[calc(100vh-120px)]">
      <a-menu-item v-for="item in menuItems" :key="item.key" @click="router.push(item.path)">
        <template #icon>
          <component :is="item.icon" class="transition-all duration-300" />
        </template>
        <span class="transition-all duration-300">{{ item.title }}</span>
      </a-menu-item>
    </a-menu>

    <div
      class="absolute bottom-0 w-full h-[40px] flex items-center justify-center cursor-pointer hover:bg-[#1890ff] transition-colors duration-300"
      @click="toggleCollapsed"
    >
      <MenuFoldOutlined v-if="!collapsed" class="text-lg text-white" />
      <MenuUnfoldOutlined v-else class="text-lg text-white" />
    </div>
  </a-layout-sider>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { useRouter, useRoute } from 'vue-router';
import { MenuFoldOutlined, MenuUnfoldOutlined } from '@ant-design/icons-vue';
import { menuItems } from '@/config/menu';

const router = useRouter();
const route = useRoute();
const collapsed = ref(false);
const selectedKeys = ref<string[]>(['home']);

// 根据当前路由路径获取菜单 key
const getMenuKeyByPath = (path: string) => {
  const item = menuItems.find((item) => item.path === path);
  return item ? item.key : 'home';
};

// 更新选中状态
const updateSelectedKeys = () => {
  selectedKeys.value = [getMenuKeyByPath(route.path)];
};

// 监听路由变化
router.afterEach(() => {
  updateSelectedKeys();
});

// 组件挂载时初始化选中状态
onMounted(() => {
  updateSelectedKeys();
});

const toggleCollapsed = () => {
  collapsed.value = !collapsed.value;
};

defineExpose({
  collapsed
});
</script>

<style scoped>
.logo-container {
  height: 32px;
  margin: 16px;
  display: flex;
  justify-content: center;
  align-items: center;
}

.logo {
  height: 48px;
  width: auto;
  transition: all 0.3s;
}

.logo.collapsed {
  height: 32px;
}
</style>
