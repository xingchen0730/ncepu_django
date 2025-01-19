import { http } from '@/utils/request';
import type { Algorithm } from '@/types/algorithm';
import type { PaginatedResponse } from '@/types/common';

interface GetAlgorithmsParams {
  page: number;
  size: number;
  name?: string;
}

export default {
  /**
   * 获取单个算法
   */
  getData(id: number): Promise<Algorithm> {
    return http.get(`/api/algorithm/${id}/`);
  },

  /**
   * 获取算法列表
   * @param params 分页参数
   */
  getPage(params: GetAlgorithmsParams): Promise<PaginatedResponse<Algorithm>> {
    return http.post('/api/algorithm/search/', params);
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
   * 获取算法列表
   */
  getList(): Promise<Algorithm[]> {
    return this.getPage({ page: 1, size: 100 }).then((res) => res.results);
  },

  /**
   * 手动加载算法
   */
  reload() {
    return http.post('/api/algorithm/reload/');
  },

  getYaml(id: number): Promise<{ content: string }> {
    return http.get(`/api/algorithm/${id}/get_yaml/`);
  },

  updateYaml(id: number, content: string): Promise<{ message: string }> {
    return http.post(`/api/algorithm/${id}/update_yaml/`, { content });
  }
};
