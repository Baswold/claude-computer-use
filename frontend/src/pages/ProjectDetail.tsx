import { useParams } from 'react-router-dom';
import { useProject } from '../hooks/useProjects';
import { useState } from 'react';
import { Modal } from '../components/Modal';
import { WorkflowForm } from '../components/WorkflowForm';
import { Link } from 'react-router-dom';
import clsx from 'clsx';
import { format } from 'date-fns';

const statusStyles = {
  active: 'bg-emerald-500/20 text-emerald-300',
  paused: 'bg-amber-500/20 text-amber-300',
  archived: 'bg-slate-500/20 text-slate-300',
};

export const ProjectDetail = () => {
  const params = useParams();
  const projectId = Number(params.projectId);
  const { data: project, isLoading } = useProject(projectId);
  const [isModalOpen, setIsModalOpen] = useState(false);

  if (isLoading) {
    return <div className="rounded-2xl border border-slate-800 bg-slate-900/40 p-10 text-center text-slate-400">Loading…</div>;
  }

  if (!project) {
    return <div className="rounded-2xl border border-slate-800 bg-slate-900/40 p-10 text-center text-slate-400">Project not found.</div>;
  }

  return (
    <div className="space-y-10">
      <section className="rounded-2xl border border-slate-800 bg-slate-900/60 p-8">
        <div className="flex flex-wrap items-start justify-between gap-6">
          <div className="space-y-4">
            <h1 className="text-3xl font-semibold text-white">{project.name}</h1>
            <p className="text-slate-300">{project.description}</p>
            <dl className="grid grid-cols-2 gap-6 text-sm text-slate-400">
              <div>
                <dt className="text-xs uppercase">Owner</dt>
                <dd className="mt-1 text-white">{project.owner}</dd>
              </div>
              <div>
                <dt className="text-xs uppercase">Last updated</dt>
                <dd className="mt-1">{format(new Date(project.updated_at), 'MMM d, yyyy')}</dd>
              </div>
            </dl>
          </div>
          <span className={clsx('rounded-full px-3 py-1 text-xs font-semibold uppercase tracking-wide', statusStyles[project.status])}>
            {project.status}
          </span>
        </div>
        <div className="mt-6 flex gap-3">
          <button
            className="rounded-full bg-violet-600 px-4 py-2 text-sm font-semibold text-white shadow-lg shadow-violet-500/30 transition hover:bg-violet-500"
            onClick={() => setIsModalOpen(true)}
          >
            New workflow
          </button>
          <Link
            to="/"
            className="rounded-full border border-slate-700 px-4 py-2 text-sm font-semibold text-slate-200 transition hover:border-violet-500 hover:text-violet-200"
          >
            Back to dashboard
          </Link>
        </div>
      </section>

      <section className="space-y-4">
        <header className="flex items-center justify-between">
          <h2 className="text-2xl font-semibold text-white">Workflows</h2>
          <span className="text-sm text-slate-400">{project.workflows.length} defined</span>
        </header>
        {project.workflows.length ? (
          <div className="grid gap-6 md:grid-cols-2">
            {project.workflows.map((workflow) => (
              <Link
                key={workflow.id}
                to={`/workflows/${workflow.id}`}
                className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6 transition hover:border-violet-500/60 hover:bg-slate-900/80"
              >
                <div className="flex items-start justify-between">
                  <div>
                    <h3 className="text-xl font-semibold text-white">{workflow.name}</h3>
                    <p className="mt-2 text-sm text-slate-400">{workflow.description}</p>
                  </div>
                  <span className="rounded-full bg-violet-500/20 px-3 py-1 text-xs uppercase tracking-wide text-violet-200">
                    {workflow.trigger}
                  </span>
                </div>
                <p className="mt-4 text-xs uppercase tracking-wide text-slate-500">Steps</p>
                <ul className="mt-2 space-y-2 text-sm text-slate-400">
                  {workflow.steps.map((step) => (
                    <li key={step.id} className="rounded-lg bg-slate-800/50 px-3 py-2">
                      <span className="font-medium text-slate-200">{step.name}</span> · {step.action_type}
                    </li>
                  ))}
                </ul>
              </Link>
            ))}
          </div>
        ) : (
          <div className="rounded-2xl border border-dashed border-slate-700 bg-slate-900/40 p-10 text-center text-slate-400">
            No workflows yet. Define one to orchestrate Claude across tools.
          </div>
        )}
      </section>

      <Modal
        title="Design a new workflow"
        description="Describe the steps Claude should execute when this automation runs."
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
      >
        <WorkflowForm projectId={project.id} onSuccess={() => setIsModalOpen(false)} />
      </Modal>
    </div>
  );
};
