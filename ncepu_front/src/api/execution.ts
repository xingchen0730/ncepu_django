import { http } from '@/utils/request';
import type { Algorithm } from '@/types/algorithm';

export interface ExecutionResult {
  id: number;
  algorithm_id: number;
  algorithm_name: string;
  parameter_json: Record<string, string | number>;
  result_json: Record<string, number[]>;
  created_at: string;
}

export default {
  /**
   * 动态运行算法
   * @param id 算法ID
   * @param params 运行参数
   */
  dynamicRun(id: number | string, params: Record<string, string | number>): Promise<ExecutionResult> {
    return http.post(`/api/algorithm/run/${id}`, params);
  },

  /**
   * 获取运行结果
   * @param id 执行ID
   */
  getResult(id: number | string): Promise<ExecutionResult> {
    return http.get(`/api/algorithm/result/${id}`);
  },

  /**
   * 获取算法列表（用于选择算法）
   */
  getAlgorithms(): Promise<Algorithm[]> {
    return http.get('/api/algorithm/list');
  }
};
