import { http } from '@/utils/request';
import router from '@/router';
import { message } from 'ant-design-vue';
import { API_URLS } from '@/constants/api';

interface Token {
  access: string;
  refresh: string;
}

interface RegisterData {
  username: string;
  password: string;
}

interface RegisterResponse {
  user: {
    id: number;
    username: string;
    email: string;
    mobile: string;
  };
  tokens: Token;
}

export const authApi = {
  // 登录
  async login(data: { username: string; password: string }): Promise<Token> {
    try {
      const response: Token = await http.post(API_URLS.AUTH.LOGIN, data);
      localStorage.setItem('accessToken', response.access);
      localStorage.setItem('refreshToken', response.refresh);
      return response;
    } catch (error: any) {
      this.handleAuthError(error);
      throw error;
    }
  },

  // 注册
  async register(data: RegisterData): Promise<RegisterResponse> {
    try {
      const response: RegisterResponse = await http.post(API_URLS.AUTH.REGISTER, data);
      // 自动保存token
      localStorage.setItem('accessToken', response.tokens.access);
      localStorage.setItem('refreshToken', response.tokens.refresh);
      return response;
    } catch (error: any) {
      this.handleRegisterError(error);
      throw error;
    }
  },

  // 刷新token
  async refreshToken(refreshToken: string): Promise<Token> {
    return await http.post(API_URLS.AUTH.REFRESH, { refresh: refreshToken });
  },

  clearAuthAndRedirectToLogin() {
    localStorage.removeItem('accessToken');
    localStorage.removeItem('refreshToken');
    router.push('/login');
  },

  handleAuthError(error: any) {
    if (error.response?.status === 401) {
      message.error('登录已过期，请重新登录');
      this.clearAuthAndRedirectToLogin();
    }
  },

  handleRegisterError(error: any) {
    if (error.response?.data) {
      const errors = error.response.data;
      // 处理验证错误
      Object.keys(errors).forEach((key) => {
        message.error(`${key}: ${errors[key].join(', ')}`);
      });
    } else {
      message.error('注册失败，请重试');
    }
  }
};
