import { useState } from 'react';
import { Link } from 'react-router-dom';
import { useDashboard, useProjects } from '../hooks/useProjects';
import { ProjectCard } from '../components/ProjectCard';
import { StatCard } from '../components/StatCard';
import { Modal } from '../components/Modal';
import { ProjectForm } from '../components/ProjectForm';

export const Dashboard = () => {
  const { data: projects, isLoading } = useProjects();
  const { data: metrics } = useDashboard();
  const [isModalOpen, setIsModalOpen] = useState(false);

  return (
    <div className="space-y-10">
      <section className="flex flex-wrap items-center justify-between gap-6">
        <div className="max-w-xl space-y-4">
          <h1 className="text-4xl font-semibold text-white">Automation control center</h1>
          <p className="text-lg text-slate-300">
            Monitor Claude-powered workflows, orchestrate new automations, and keep human operators informed from a single
            mission control interface.
          </p>
          <div className="flex gap-3">
            <button
              className="rounded-full bg-violet-600 px-5 py-2 text-sm font-semibold text-white shadow-lg shadow-violet-500/30 transition hover:bg-violet-500"
              onClick={() => setIsModalOpen(true)}
            >
              New project
            </button>
            <Link
              to="https://docs.anthropic.com/en/docs/agents-and-tools/tool-use/computer-use-tool"
              className="rounded-full border border-slate-700 px-5 py-2 text-sm font-semibold text-slate-200 transition hover:border-violet-500 hover:text-violet-200"
              target="_blank"
            >
              Computer use best practices
            </Link>
          </div>
        </div>
        {metrics ? (
          <dl className="grid w-full max-w-lg grid-cols-2 gap-4">
            <StatCard label="Total projects" value={metrics.total_projects.toString()} helper="Claude automation initiatives" />
            <StatCard label="Active workflows" value={metrics.active_workflows.toString()} helper="Ready to run" />
            <StatCard
              label="Success rate"
              value={`${metrics.success_rate.toFixed(1)}%`}
              helper="Across last 7 days"
            />
            <StatCard
              label="Avg. runtime"
              value={`${metrics.average_run_time_minutes.toFixed(1)}m`}
              helper="Based on recent runs"
            />
          </dl>
        ) : null}
      </section>

      <section className="space-y-4">
        <header className="flex items-center justify-between">
          <h2 className="text-2xl font-semibold text-white">Projects</h2>
          <span className="text-sm text-slate-400">{projects?.length ?? 0} orchestrations</span>
        </header>
        {isLoading ? (
          <div className="rounded-2xl border border-slate-800 bg-slate-900/40 p-10 text-center text-slate-400">
            Loading projects…
          </div>
        ) : projects && projects.length ? (
          <div className="grid gap-6 md:grid-cols-2">
            {projects.map((project) => (
              <ProjectCard key={project.id} project={project} />
            ))}
          </div>
        ) : (
          <div className="rounded-2xl border border-dashed border-slate-700 bg-slate-900/40 p-10 text-center text-slate-400">
            No projects yet. Create one to start orchestrating Claude workflows.
          </div>
        )}
      </section>

      <Modal
        title="Create a new automation project"
        description="Define a dedicated space for coordinating Claude computer use workflows."
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
      >
        <ProjectForm onSuccess={() => setIsModalOpen(false)} />
      </Modal>
    </div>
  );
};
