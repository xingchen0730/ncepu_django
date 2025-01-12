declare module 'ncepu' {
  interface Response<T> {
    success: boolean;
    message: string;
    data: T;
  }
  interface Token {
    accessToken: string;
    refreshToken: string;
    expires: number;
  }
  interface Algorithm {
    id?: number;
    name: string;
    library_location: string;
    parameter_json: Parameter[];
    result_json: Graphics[];
    description?: string;
  }

  interface AlgorithmResult {
    id: number;
    algorithm_id: number;
    algorithm_name: string;
    parameter_json: Record<string, string | number>;
    result_json: Record<string, string | number | list>;
    created_at: string;
  }

  interface Parameter {
    name: string;
    type: string;
    default_value?: string;
    description?: string;
  }

  interface Graphics {
    code: string;
    name: string;
    type: string;
    description?: string;
  }

  interface GraphicsResult {
    code: string;
    name: string;
    type: string;
    data: [];
  }
}
