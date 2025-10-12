import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import {
  createProject,
  createRun,
  createWorkflow,
  fetchDashboardMetrics,
  fetchProject,
  fetchProjects,
  fetchRunsForWorkflow,
  fetchWorkflow,
  updateRunStatus,
} from '../api/projects';
import type { AutomationRun, DashboardMetrics, Project, RunStatus, Workflow } from '../types';

const createKey = (...parts: (string | number)[]) => ['orchestrator', ...parts];

export const useProjects = () =>
  useQuery<Project[]>({
    queryKey: createKey('projects'),
    queryFn: fetchProjects,
  });

export const useProject = (id: number) =>
  useQuery<Project>({
    queryKey: createKey('projects', id),
    queryFn: () => fetchProject(id),
  });

export const useWorkflow = (id: number) =>
  useQuery<Workflow>({
    queryKey: createKey('workflows', id),
    queryFn: () => fetchWorkflow(id),
  });

export const useRuns = (workflowId: number) =>
  useQuery<AutomationRun[]>({
    queryKey: createKey('workflows', workflowId, 'runs'),
    queryFn: () => fetchRunsForWorkflow(workflowId),
  });

export const useDashboard = () =>
  useQuery<DashboardMetrics>({
    queryKey: createKey('dashboard', 'metrics'),
    queryFn: fetchDashboardMetrics,
    staleTime: 30_000,
  });

export const useCreateProject = () => {
  const client = useQueryClient();
  return useMutation({
    mutationFn: createProject,
    onSuccess: () => {
      client.invalidateQueries({ queryKey: createKey('projects') });
      client.invalidateQueries({ queryKey: createKey('dashboard', 'metrics') });
    },
  });
};

export const useCreateWorkflow = (projectId: number) => {
  const client = useQueryClient();
  return useMutation({
    mutationFn: (payload: Parameters<typeof createWorkflow>[1]) => createWorkflow(projectId, payload),
    onSuccess: () => {
      client.invalidateQueries({ queryKey: createKey('projects', projectId) });
      client.invalidateQueries({ queryKey: createKey('projects') });
    },
  });
};

export const useCreateRun = (workflowId: number) => {
  const client = useQueryClient();
  return useMutation({
    mutationFn: (payload: Parameters<typeof createRun>[1]) => createRun(workflowId, payload),
    onSuccess: () => {
      client.invalidateQueries({ queryKey: createKey('workflows', workflowId, 'runs') });
      client.invalidateQueries({ queryKey: createKey('dashboard', 'metrics') });
    },
  });
};

export const useUpdateRunStatus = (workflowId: number) => {
  const client = useQueryClient();
  return useMutation({
    mutationFn: ({ runId, status }: { runId: number; status: RunStatus }) => updateRunStatus(runId, status),
    onSuccess: () => {
      client.invalidateQueries({ queryKey: createKey('workflows', workflowId, 'runs') });
      client.invalidateQueries({ queryKey: createKey('dashboard', 'metrics') });
    },
  });
};
