import { http } from '@/utils/request';
import type { JobsResponse, SchedulerResponse } from '@/types/scheduler';

export default {
  getJobs(): Promise<JobsResponse> {
    return http.get('/api/scheduler/jobs/');
  },

  start() {
    return http.post<SchedulerResponse>('/api/scheduler/start/');
  },

  shutdown() {
    return http.post<SchedulerResponse>('/api/scheduler/shutdown/');
  },

  pauseJob(jobId: string) {
    return http.post<SchedulerResponse>(`/api/scheduler/${jobId}/pause_job/`);
  },

  resumeJob(jobId: string) {
    return http.post<SchedulerResponse>(`/api/scheduler/${jobId}/resume_job/`);
  },

  deleteJob(jobId: string) {
    return http.delete(`/api/scheduler/jobs/${jobId}/`);
  },

  cleanup() {
    return http.post('/api/scheduler/cleanup/');
  },

  startJob(jobId: string) {
    return http.post(`/api/scheduler/jobs/${jobId}/start/`);
  },

  stopJob(jobId: string) {
    return http.post(`/api/scheduler/jobs/${jobId}/stop/`);
  }
};
