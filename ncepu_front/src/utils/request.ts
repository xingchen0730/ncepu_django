import axios from 'axios';
import { message } from 'ant-design-vue';
import router from '../router';
import { authApi } from '../api/auth';

// 创建 axios 实例
const request = axios.create({
  baseURL: import.meta.env.VITE_API_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
});

// 是否正在刷新token
let isRefreshing = false;
// 重试队列
let retryQueue: ((token: string) => void)[] = [];

// 请求拦截器
request.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('accessToken');
    if (token) {
      config.headers['Authorization'] = token;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// 响应拦截器
request.interceptors.response.use(
  (response) => {
    return response.data;
  },
  async (error) => {
    const { config, response } = error;

    if (response?.status === 401) {
      const refreshToken = localStorage.getItem('refreshToken');

      if (!refreshToken) {
        message.error('登录已过期，请重新登录');
        localStorage.removeItem('accessToken');
        localStorage.removeItem('refreshToken');
        router.push('/login');
        return Promise.reject(error);
      }

      if (!isRefreshing) {
        isRefreshing = true;

        try {
          const res = await authApi.refreshToken(refreshToken);
          localStorage.setItem('accessToken', res.data.access);
          localStorage.setItem('refreshToken', res.data.refresh);

          // 重试队列中的请求
          retryQueue.forEach((cb) => cb(res.data.access));
          retryQueue = [];

          // 重试当前请求
          config.headers['Authorization'] = res.data.access;
          return request(config);
        } catch (refreshError) {
          message.error('登录已过期，请重新登录');
          localStorage.removeItem('accessToken');
          localStorage.removeItem('refreshToken');
          router.push('/login');
          return Promise.reject(refreshError);
        } finally {
          isRefreshing = false;
        }
      } else {
        // 将请求加入重试队列
        return new Promise((resolve) => {
          retryQueue.push((accessToken: string) => {
            config.headers['Authorization'] = accessToken;
            resolve(request(config));
          });
        });
      }
    }

    // 其他错误处理
    if (response) {
      switch (response.status) {
        case 403:
          message.error('没有权限访问');
          break;
        case 404:
          message.error('请求的资源不存在');
          break;
        case 500:
          message.error('服务器错误');
          break;
        default:
          message.error(response.data?.message || '请求失败');
      }
    } else {
      message.error('网络错误，请检查网络连接');
    }

    return Promise.reject(error);
  }
);

export { request as http };
