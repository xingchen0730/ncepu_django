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
  description: string;
  parameter_json: Parameter[];
  result_json: Graphics[];
}
