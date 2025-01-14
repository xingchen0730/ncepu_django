import { http } from '@/utils/request';
import type { Algorithm } from '@/types/algorithm';
import type { PaginatedResponse } from '@/types/common';

export default {
  /**
   * 获取算法列表
   * @param params 分页参数
   */
  getPage(page = 1, size = 10): Promise<PaginatedResponse<Algorithm>> {
    return http.get(`/api/algorithm/?page=${page}&size=${size}`);
  },

  /**
   * 添加算法
   */
  addData(data: Algorithm) {
    return http.post<Algorithm>('/api/algorithm/', data);
  },

  /**
   * 更新算法
   */
  updateData(id: number | string, data: Algorithm) {
    return http.put<Algorithm>(`/api/algorithm/${id}`, data);
  },

  /**
   * 删除算法
   */
  deleteData(id: number | string) {
    return http.delete<void>(`/api/algorithm/${id}`);
  },

  /**
   * 获取算法列表（用于选择算法）
   */
  getAlgorithms(page = 1, pageSize = 100): Promise<PaginatedResponse<Algorithm>> {
    return http.get('/api/algorithm', {
      params: {
        page,
        page_size: pageSize
      }
    });
  }
};
