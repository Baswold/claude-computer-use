import { formatDistanceToNow } from 'date-fns';
import type { AutomationRun } from '../types';
import clsx from 'clsx';

interface RunListProps {
  runs: AutomationRun[];
  onUpdateStatus?: (runId: number, status: AutomationRun['status']) => void;
}

const statusStyles: Record<AutomationRun['status'], string> = {
  pending: 'bg-slate-800 text-slate-200',
  running: 'bg-amber-500/20 text-amber-300',
  completed: 'bg-emerald-500/20 text-emerald-300',
  failed: 'bg-rose-500/20 text-rose-300',
  cancelled: 'bg-slate-500/20 text-slate-300',
};

export const RunList = ({ runs, onUpdateStatus }: RunListProps) => (
  <div className="rounded-2xl border border-slate-800 bg-slate-900/60">
    <div className="border-b border-slate-800 px-6 py-4">
      <h3 className="text-lg font-semibold text-white">Recent automation runs</h3>
      <p className="mt-1 text-sm text-slate-400">Monitor real-time run progress and intervene when needed.</p>
    </div>
    <ul className="divide-y divide-slate-800">
      {runs.map((run) => (
        <li key={run.id} className="flex flex-col gap-4 px-6 py-5 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <div className="flex items-center gap-3">
              <span className={clsx('rounded-full px-3 py-1 text-xs font-semibold uppercase tracking-wide', statusStyles[run.status])}>
                {run.status}
              </span>
              <span className="text-sm text-slate-400">Triggered by {run.triggered_by}</span>
            </div>
            <p className="mt-2 text-sm text-slate-300">{run.notes}</p>
            <dl className="mt-3 flex flex-wrap gap-6 text-xs text-slate-500">
              <div>
                <dt className="uppercase tracking-wide">Started</dt>
                <dd className="mt-1 text-slate-300">{formatDistanceToNow(new Date(run.started_at), { addSuffix: true })}</dd>
              </div>
              {run.finished_at ? (
                <div>
                  <dt className="uppercase tracking-wide">Finished</dt>
                  <dd className="mt-1 text-slate-300">{formatDistanceToNow(new Date(run.finished_at), { addSuffix: true })}</dd>
                </div>
              ) : null}
              <div>
                <dt className="uppercase tracking-wide">Events</dt>
                <dd className="mt-1 text-slate-300">{run.events.length}</dd>
              </div>
            </dl>
            <ul className="mt-3 space-y-2 text-sm text-slate-400">
              {run.events.slice(-3).map((event) => (
                <li key={event.id} className="rounded-lg bg-slate-800/60 px-3 py-2">
                  <span className="font-medium text-slate-200">{event.status}</span>: {event.message}
                </li>
              ))}
            </ul>
          </div>
          {onUpdateStatus ? (
            <div className="flex gap-2 self-end text-sm lg:self-center">
              {(['completed', 'failed', 'cancelled'] as AutomationRun['status'][]).map((status) => (
                <button
                  key={status}
                  className="rounded-full border border-slate-700 px-4 py-2 text-slate-200 transition hover:border-violet-500 hover:text-violet-200"
                  onClick={() => onUpdateStatus(run.id, status)}
                >
                  Mark {status}
                </button>
              ))}
            </div>
          ) : null}
        </li>
      ))}
    </ul>
  </div>
);
