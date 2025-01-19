import { http } from '@/utils/request';
import type { Algorithm, AlgorithmResult } from '@/types/algorithm';
import type { PaginatedResponse } from '@/types/common';

export interface ExecutionResult {
  id: number;
  algorithm_id: number;
  algorithm_name: string;
  parameter_json: Record<string, string | number>;
  result_json: Record<string, number[]>;
  created_at: string;
}

export default {
  run(id: number, params: Record<string, any>) {
    return http.post(`/api/algorithm/${id}/run/`, params);
  },

  listWithLatestResult(params: { page: number; size: number; name?: string }): Promise<
    PaginatedResponse<
      Algorithm & {
        latest_status?: string;
        latest_started_at?: string;
        latest_completed_at?: string;
        latest_result_id?: number;
      }
    >
  > {
    return http.post('/api/algorithm/list_with_latest_result/', params);
  },

  getHistory(id: number): Promise<AlgorithmResult[]> {
    return http.get(`/api/algorithm/${id}/history/`);
  }
};
