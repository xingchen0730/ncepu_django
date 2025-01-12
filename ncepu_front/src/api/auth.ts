import { http } from '@/utils/request'
import router from '@/router'
import { message } from 'ant-design-vue'

// 定义接口返回类型
interface AuthResponse {
  message: string
  success: boolean
  data: Token
}

interface Token {
  access: string
  refresh: string
}

export const authApi = {
  // 登录
  async login(data: { username: string; password: string }): Promise<Token> {
    try {
      const response: Token = await http.post('/api/token/login', data)
      console.log(response)
      localStorage.setItem('accessToken', response.access)
      localStorage.setItem('refreshToken', response.refresh)
      return response
    } catch (error: any) {
      if (error.response?.status === 401) {
        message.error('登录已过期，请重新登录')
        localStorage.removeItem('accessToken')
        localStorage.removeItem('refreshToken')
        router.push('/login')
      }
      throw error
    }
  },

  // 注册
  register(data: { username: string; password: string }): Promise<AuthResponse> {
    return http.post('/api/everest/register', data)
  },

  // 刷新token
  async refreshToken(refreshToken: string): Promise<AuthResponse> {
    try {
      return await http.post('/api/token/refresh', { refreshToken })
    } catch (error: any) {
      if (error.response?.status === 401) {
        message.error('登录已过期，请重新登录')
        localStorage.removeItem('accessToken')
        localStorage.removeItem('refreshToken')
        router.push('/login')
      }
      throw error
    }
  }
}
