import { http } from '@/utils/request';
import type { AlgorithmResult } from '@/types/algorithm';
import type { PaginatedResponse } from '@/types/common';

export default {
  /**
   * 获取算法最新执行结果
   */
  getLatest(algorithm_id: number): Promise<AlgorithmResult> {
    return http.get(`/api/algorithm-result/latest/`, {
      params: { algorithm_id }
    });
  },

  run(id: number, params: Record<string, any>) {
    return http.post(`/api/algorithm-result/${id}/run/`, params);
  },

  listWithLatestResult(params: { page: number; size: number; name?: string }): Promise<PaginatedResponse<AlgorithmResult>> {
    return http.post('/api/algorithm-result/list_with_latest_result/', params);
  },

  getHistory(id: number): Promise<AlgorithmResult[]> {
    return http.get(`/api/algorithm-result/${id}/history/`);
  }
};
