import { http } from '@/utils/request';
import type { PaginatedResponse } from '@/types/common';

export interface DataFile {
  id: number;
  name: string;
  file_path: string;
  folder_path: string;
  file_size: number;
  file_type: string;
  description: string;
  created_at: string;
}

export const dataApi = {
  getFiles(): Promise<PaginatedResponse<DataFile>> {
    return http.post('/api/data-file/search/');
  },

  uploadFile(formData: FormData): Promise<DataFile> {
    return http.post('/api/data-file/', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    });
  },

  deleteFile(id: number): Promise<void> {
    return http.delete(`/api/data-file/${id}/`);
  },

  updateDetail(id: number, description: string): Promise<void> {
    return http.post(`/api/data-file/${id}/update_detail/`, { description });
  }
};
