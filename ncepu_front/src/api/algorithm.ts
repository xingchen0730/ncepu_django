import { http } from '@/utils/request';
import type { Algorithm } from '@/types/algorithm';

interface PageParams {
  page?: number;
  size?: number;
}

export interface PageResponse<T> {
  records: T[];
  currentPage: number;
  size: number;
  totalPages: number;
  totalElements: number;
}

export default {
  /**
   * 获取算法列表
   * @param params 分页参数
   */
  getPage(params: PageParams = { page: 1, size: 10 }): Promise<PageResponse<Algorithm>> {
    return http.get('/api/algorithm', {
      params: {
        page: params.page,
        per_page: params.size
      }
    });
  },

  /**
   * 添加算法
   */
  addData(data: Algorithm) {
    return http.post<Algorithm>('/api/algorithm', data);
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
   * 获取算法列表（用于下拉选择等）
   */
  getList(name?: string): Promise<Algorithm[]> {
    const url = name ? `/api/algorithm/list?name=${name}` : '/api/algorithm/list';
    return http.get(url);
  }
};
