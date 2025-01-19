import { http } from '@/utils/request';
import type { PaginatedResponse } from '@/types/common';

export interface SystemConfig {
  id: number;
  key: string;
  value: string;
  description: string;
  created_at: string;
  updated_at: string;
}

export const configApi = {
  getConfigs(): Promise<PaginatedResponse<SystemConfig>> {
    return http.get('/api/configs/');
  },

  getConfig(id: number): Promise<SystemConfig> {
    return http.get(`/api/configs/${id}/`);
  },

  createConfig(data: Partial<SystemConfig>): Promise<SystemConfig> {
    return http.post('/api/configs/', data);
  },

  updateConfig(id: number, data: Partial<SystemConfig>): Promise<SystemConfig> {
    return http.put(`/api/configs/${id}/`, data);
  },

  deleteConfig(id: number) {
    return http.delete(`/api/configs/${id}/`);
  }
};
