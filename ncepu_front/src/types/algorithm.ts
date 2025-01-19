export interface Parameter {
  name: string;
  type: string;
  default_value: string;
  description: string;
}

export interface Graphics {
  code: string;
  name: string;
  type: string;
  description: string;
}

export interface Algorithm {
  id?: number;
  name: string;
  library_location: string;
  parameter_json: any[];
  result_json: any[];
  description: string;
  created_at?: string;
  updated_at?: string;
}

export interface AlgorithmResult {
  id: number;
  algorithm_id: number;
  algorithm_name: string;
  parameter_json: Record<string, any>;
  result_json: Record<string, any>;
  status: 'pending' | 'running' | 'completed' | 'failed';
  started_at: string;
  completed_at?: string;
}
