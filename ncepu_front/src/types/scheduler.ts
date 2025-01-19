export interface Job {
  id: string;
  name: string;
  func: string;
  trigger: string;
  next_run_time: string | null;
  running: boolean;
}

export interface JobsResponse {
  jobs: Job[];
  scheduler_running: boolean;
}

export interface SchedulerResponse {
  message: string;
}
