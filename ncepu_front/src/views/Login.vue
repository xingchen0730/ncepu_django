<template>
  <div class="min-h-screen flex items-center justify-center bg-gray-50">
    <div class="max-w-md w-full mx-4">
      <div class="bg-white p-8 rounded-lg shadow-sm border border-gray-200">
        <h2 class="text-center text-xl mb-6">算法管理系统</h2>
        <a-form :model="formData" @finish="handleSubmit" :rules="rules" layout="vertical" class="space-y-2">
          <!-- 用户名 -->
          <a-form-item label="用户名" name="username">
            <a-input v-model:value="formData.username" placeholder="请输入用户名" />
          </a-form-item>

          <!-- 密码 -->
          <a-form-item label="密码" name="password">
            <a-input-password v-model:value="formData.password" placeholder="请输入密码" />
          </a-form-item>

          <!-- 按钮组 -->
          <div class="space-y-4">
            <a-button type="primary" html-type="submit" :loading="loading" class="w-full h-10"> 登录 </a-button>
            <a-button class="w-full h-10" @click="router.push('/register')"> 注册账号 </a-button>
          </div>
        </a-form>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
  import { ref, reactive } from 'vue'
  import { useRouter } from 'vue-router'
  import { message } from 'ant-design-vue'
  import { authApi } from '../api/auth'

  const router = useRouter()
  const loading = ref(false)

  // 表单数据
  const formData = reactive({
    username: 'admin',
    password: '123456'
  })

  // 表单验证规则
  const rules = {
    username: [{ required: true, message: '请输入用户名' }],
    password: [
      { required: true, message: '请输入密码' },
      { min: 6, message: '密码长度不能小于6位' }
    ]
  }

  // 提交处理
  const handleSubmit = async () => {
    loading.value = true
    try {
      authApi.login(formData)
      message.success('登录成功')
      router.push('/')
    } catch (error) {
      console.error('登录失败:', error)
    } finally {
      loading.value = false
    }
  }
</script>
