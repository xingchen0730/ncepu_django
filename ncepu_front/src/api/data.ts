import { http } from '@/utils/request';
import type { PaginatedResponse } from '@/types/common';

export interface DataFile {
  id: number;
  name: string;
  file_path: string;
  file_size: number;
  file_type: string;
  description: string;
  created_at: string;
}

export const dataApi = {
  getFiles(): Promise<PaginatedResponse<DataFile>> {
    return http.get('/api/data-files/');
  },

  uploadFile(formData: FormData): Promise<DataFile> {
    return http.post('/api/data-files/', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    });
  },

  downloadFile(id: number): Promise<any> {
    return http.get(`/api/data-files/${id}/download/`, {
      responseType: 'blob'
    });
  },

  deleteFile(id: number): Promise<void> {
    return http.delete(`/api/data-files/${id}/`);
  }
};
