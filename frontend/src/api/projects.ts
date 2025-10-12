import { api } from './client';
import type { AutomationRun, DashboardMetrics, Project, RunStatus, Workflow } from '../types';

export const fetchProjects = async (): Promise<Project[]> => {
  const { data } = await api.get<Project[]>('/projects');
  return data;
};

export const createProject = async (payload: {
  name: string;
  description?: string;
  owner: string;
  status?: string;
}): Promise<Project> => {
  const { data } = await api.post<Project>('/projects', payload);
  return data;
};

export const fetchProject = async (id: number): Promise<Project> => {
  const { data } = await api.get<Project>(`/projects/${id}`);
  return data;
};

export const createWorkflow = async (projectId: number, payload: {
  name: string;
  description?: string;
  trigger: string;
  steps: Array<{
    name: string;
    description?: string;
    order: number;
    action_type: string;
    config: Record<string, unknown>;
  }>;
}): Promise<Workflow> => {
  const { data } = await api.post<Workflow>(`/workflows/projects/${projectId}`, payload);
  return data;
};

export const fetchWorkflow = async (id: number): Promise<Workflow> => {
  const { data } = await api.get<Workflow>(`/workflows/${id}`);
  return data;
};

export const createRun = async (
  workflowId: number,
  payload: { triggered_by: string; notes?: string }
): Promise<AutomationRun> => {
  const { data } = await api.post<AutomationRun>(`/runs/workflows/${workflowId}`, payload);
  return data;
};

export const updateRunStatus = async (
  runId: number,
  status: RunStatus
): Promise<AutomationRun> => {
  const { data } = await api.patch<AutomationRun>(`/runs/${runId}`, { status });
  return data;
};

export const fetchRunsForWorkflow = async (workflowId: number): Promise<AutomationRun[]> => {
  const { data } = await api.get<AutomationRun[]>(`/runs/workflows/${workflowId}`);
  return data;
};

export const fetchDashboardMetrics = async (): Promise<DashboardMetrics> => {
  const { data } = await api.get<DashboardMetrics>('/dashboard/metrics');
  return data;
};
