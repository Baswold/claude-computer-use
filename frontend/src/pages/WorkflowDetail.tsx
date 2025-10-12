import { useParams } from 'react-router-dom';
import { useRuns, useUpdateRunStatus, useWorkflow } from '../hooks/useProjects';
import { WorkflowTimeline } from '../components/WorkflowTimeline';
import { RunList } from '../components/RunList';
import { Modal } from '../components/Modal';
import { useState } from 'react';
import { RunTriggerForm } from '../components/RunTriggerForm';
import { RunPerformanceChart } from '../components/RunPerformanceChart';

export const WorkflowDetail = () => {
  const params = useParams();
  const workflowId = Number(params.workflowId);
  const { data: workflow, isLoading } = useWorkflow(workflowId);
  const { data: runs } = useRuns(workflowId);
  const updateStatus = useUpdateRunStatus(workflowId);
  const [isModalOpen, setIsModalOpen] = useState(false);

  if (isLoading || !workflow) {
    return <div className="rounded-2xl border border-slate-800 bg-slate-900/40 p-10 text-center text-slate-400">Loading…</div>;
  }

  return (
    <div className="space-y-10">
      <section className="grid gap-6 lg:grid-cols-[2fr,1fr]">
        <WorkflowTimeline workflow={workflow} />
        <div className="space-y-6">
          <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6">
            <h3 className="text-lg font-semibold text-white">Launch this workflow</h3>
            <p className="mt-1 text-sm text-slate-400">
              Trigger Claude to execute each step with full observability and guardrails.
            </p>
            <button
              className="mt-4 w-full rounded-full bg-emerald-600 px-4 py-2 font-semibold text-white shadow-lg shadow-emerald-500/30 transition hover:bg-emerald-500"
              onClick={() => setIsModalOpen(true)}
            >
              Start new run
            </button>
          </div>
          <RunPerformanceChart runs={runs ?? []} />
        </div>
      </section>

      <RunList
        runs={runs ?? []}
        onUpdateStatus={(runId, status) => updateStatus.mutate({ runId, status })}
      />

      <Modal
        title="Trigger workflow"
        description="Capture context for Claude before starting the run."
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
      >
        <RunTriggerForm workflowId={workflowId} onSuccess={() => setIsModalOpen(false)} />
      </Modal>
    </div>
  );
};
