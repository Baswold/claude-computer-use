import { Link } from 'react-router-dom';
import type { Project } from '../types';
import { format } from 'date-fns';
import clsx from 'clsx';

interface ProjectCardProps {
  project: Project;
}

const statusStyles: Record<Project['status'], string> = {
  active: 'bg-emerald-500/20 text-emerald-300',
  paused: 'bg-amber-500/20 text-amber-300',
  archived: 'bg-slate-500/20 text-slate-300',
};

export const ProjectCard = ({ project }: ProjectCardProps) => {
  return (
    <Link
      to={`/projects/${project.id}`}
      className="group block rounded-2xl border border-slate-800 bg-slate-900/60 p-6 transition hover:border-violet-500/60 hover:bg-slate-900/80"
    >
      <div className="flex items-start justify-between gap-4">
        <div>
          <h3 className="text-xl font-semibold text-white group-hover:text-violet-200">{project.name}</h3>
          <p className="mt-2 text-sm text-slate-400">{project.description}</p>
        </div>
        <span className={clsx('rounded-full px-3 py-1 text-xs font-semibold uppercase tracking-wide', statusStyles[project.status])}>
          {project.status}
        </span>
      </div>
      <dl className="mt-6 grid grid-cols-2 gap-4 text-sm text-slate-400">
        <div>
          <dt className="text-xs uppercase">Owner</dt>
          <dd className="mt-1 text-white">{project.owner}</dd>
        </div>
        <div>
          <dt className="text-xs uppercase">Updated</dt>
          <dd className="mt-1">{format(new Date(project.updated_at), 'MMM d, yyyy')}</dd>
        </div>
      </dl>
      <div className="mt-6 flex items-center gap-3 text-sm text-slate-400">
        <span className="inline-flex h-8 w-8 items-center justify-center rounded-full bg-violet-500/20 text-violet-200">
          {project.workflows.length}
        </span>
        active workflows
      </div>
    </Link>
  );
};
