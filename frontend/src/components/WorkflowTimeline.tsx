import { format } from 'date-fns';
import type { Workflow } from '../types';

interface WorkflowTimelineProps {
  workflow: Workflow;
}

export const WorkflowTimeline = ({ workflow }: WorkflowTimelineProps) => (
  <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6">
    <header className="flex flex-wrap items-baseline justify-between gap-4">
      <div>
        <h2 className="text-2xl font-semibold text-white">{workflow.name}</h2>
        <p className="mt-1 text-sm text-slate-400">{workflow.description}</p>
      </div>
      <div className="text-right text-sm text-slate-400">
        <div className="text-xs uppercase tracking-wide text-slate-500">Trigger</div>
        <div className="mt-1 rounded-full bg-violet-500/20 px-3 py-1 font-medium text-violet-200">
          {workflow.trigger}
        </div>
      </div>
    </header>
    <p className="mt-6 text-xs uppercase tracking-wide text-slate-500">Steps</p>
    <ol className="mt-4 space-y-4">
      {workflow.steps.map((step, index) => (
        <li key={step.id} className="flex items-start gap-4">
          <div className="flex h-10 w-10 items-center justify-center rounded-full border border-violet-500/60 bg-violet-500/10 text-sm font-semibold text-violet-100">
            {index + 1}
          </div>
          <div>
            <h3 className="text-lg font-medium text-white">{step.name}</h3>
            <p className="mt-1 text-sm text-slate-400">{step.description}</p>
            <dl className="mt-2 flex gap-4 text-xs text-slate-500">
              <div>
                <dt className="uppercase tracking-wide">Action</dt>
                <dd className="mt-1 rounded bg-slate-800 px-2 py-1 text-slate-200">{step.action_type}</dd>
              </div>
              <div>
                <dt className="uppercase tracking-wide">Config</dt>
                <dd className="mt-1 text-slate-300">
                  {Object.entries(step.config || {}).map(([key, value]) => (
                    <span key={key} className="mr-3 inline-flex items-center gap-1 rounded bg-slate-800/80 px-2 py-1">
                      <span className="text-slate-500">{key}:</span>
                      <span className="text-slate-200">{String(value)}</span>
                    </span>
                  ))}
                  {Object.keys(step.config || {}).length === 0 ? 'No configuration' : null}
                </dd>
              </div>
            </dl>
          </div>
        </li>
      ))}
    </ol>
    <p className="mt-6 text-xs uppercase tracking-wide text-slate-500">Created</p>
    <p className="mt-2 text-sm text-slate-400">{format(new Date(workflow.created_at), 'MMM d, yyyy p')}</p>
  </div>
);
