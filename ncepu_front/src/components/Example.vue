<template>
  <div class="space-y-4">
    <h2 class="text-lg font-medium text-gray-700">{{ title }}</h2>
    <a-button type="primary" @click="increment">
      计数: {{ count }}
    </a-button>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'

const count = ref(0)
const title = ref('这是一个使用 Ant Design Vue 的示例组件')

const increment = () => {
  count.value++
}

</script> 