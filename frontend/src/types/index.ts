export type ProjectStatus = 'active' | 'paused' | 'archived';
export type WorkflowTrigger = 'manual' | 'scheduled' | 'event';
export type StepType = 'browser' | 'command' | 'api' | 'human';
export type RunStatus = 'pending' | 'running' | 'completed' | 'failed' | 'cancelled';

export interface WorkflowStep {
  id: number;
  name: string;
  description?: string | null;
  order: number;
  action_type: StepType;
  config: Record<string, unknown>;
}

export interface Workflow {
  id: number;
  project_id: number;
  name: string;
  description?: string | null;
  trigger: WorkflowTrigger;
  created_at: string;
  steps: WorkflowStep[];
}

export interface Project {
  id: number;
  name: string;
  description?: string | null;
  owner: string;
  status: ProjectStatus;
  created_at: string;
  updated_at: string;
  workflows: Workflow[];
}

export interface RunEvent {
  id: number;
  run_id: number;
  step_id?: number | null;
  status: string;
  message: string;
  context: Record<string, unknown>;
  timestamp: string;
}

export interface AutomationRun {
  id: number;
  workflow_id: number;
  status: RunStatus;
  triggered_by: string;
  notes?: string | null;
  started_at: string;
  finished_at?: string | null;
  events: RunEvent[];
}

export interface DashboardMetrics {
  total_projects: number;
  active_workflows: number;
  runs_last_7_days: number;
  success_rate: number;
  average_run_time_minutes: number;
}
