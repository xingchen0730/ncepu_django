import { http } from '@/utils/request';
import router from '@/router';
import { message } from 'ant-design-vue';

interface Token {
  access: string;
  refresh: string;
}

export const authApi = {
  // 登录
  async login(data: { username: string; password: string }): Promise<Token> {
    try {
      const response: Token = await http.post('/api/token/login/', data);
      localStorage.setItem('accessToken', response.access);
      localStorage.setItem('refreshToken', response.refresh);
      return response;
    } catch (error: any) {
      if (error.response?.status === 401) {
        message.error('登录已过期，请重新登录');
        localStorage.removeItem('accessToken');
        localStorage.removeItem('refreshToken');
        router.push('/login');
      }
      throw error;
    }
  },

  // 刷新token
  async refreshToken(refreshToken: string): Promise<Token> {
    try {
      return await http.post('/api/token/refresh/', { refresh: refreshToken });
    } catch (error: any) {
      if (error.response?.status === 401) {
        message.error('登录已过期，请重新登录');
        localStorage.removeItem('accessToken');
        localStorage.removeItem('refreshToken');
        router.push('/login');
      }
      throw error;
    }
  }
};
