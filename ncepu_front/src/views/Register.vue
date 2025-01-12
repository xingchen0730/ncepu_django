<template>
  <div class="min-h-screen flex items-center justify-center bg-gray-50">
    <div class="max-w-md w-full mx-4">
      <div class="bg-white p-8 rounded-lg shadow-sm border border-gray-200">
        <a-form
          :model="formData"
          @finish="handleSubmit"
          :rules="rules"
          layout="vertical"
          class="space-y-2"
        >
          <!-- 用户名 -->
          <a-form-item
            label="用户名"
            name="username"
          >
            <a-input
              v-model:value="formData.username"
              placeholder="请输入用户名"
            />
          </a-form-item>

          <!-- 密码 -->
          <a-form-item
            label="密码"
            name="password"
          >
            <a-input-password
              v-model:value="formData.password"
              placeholder="请输入密码"
            />
          </a-form-item>

          <!-- 确认密码 -->
          <a-form-item
            label="确认密码"
            name="confirmPassword"
          >
            <a-input-password
              v-model:value="formData.confirmPassword"
              placeholder="请再次输入密码"
            />
          </a-form-item>

          <!-- 按钮组 -->
          <div class="space-y-4 pt-2">
            <a-button
              type="primary"
              html-type="submit"
              :loading="loading"
              class="w-full h-10"
            >
              注册
            </a-button>
            <a-button
              class="w-full h-10"
              @click="router.push('/login')"
            >
              返回登录
            </a-button>
          </div>
        </a-form>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue';
import { useRouter } from 'vue-router';
import { message } from 'ant-design-vue';
import { authApi } from '@/api/auth';

const router = useRouter();
const loading = ref(false);

// 表单数据
const formData = reactive({
  username: '',
  password: '',
  confirmPassword: ''
});

// 验证规则
const validateConfirmPassword = async (_rule: any, value: string) => {
  if (!value) {
    return Promise.reject('请再次输入密码');
  }
  if (value !== formData.password) {
    return Promise.reject('两次密码不一致');
  }
  return Promise.resolve();
};

const rules = {
  username: [
    { required: true, message: '请输入用户名' },
    { max: 255, message: '用户名过长' }
  ],
  password: [
    { required: true, message: '请输入密码' },
    { max: 255, message: '密码过长' },
    { min: 6, message: '密码长度不能小于6位' }
  ],
  confirmPassword: [
    { required: true, message: '请再次输入密码' },
    { validator: validateConfirmPassword }
  ]
};

// 提交表单
const handleSubmit = async (values: any) => {
  try {
    loading.value = true;
    await authApi.register({
      username: values.username,
      password: values.password
    });
    message.success('注册成功');
    router.push('/login');
  } catch (error) {
    console.error('注册失败:', error);
    message.error('注册失败，请重试');
  } finally {
    loading.value = false;
  }
};
</script> 