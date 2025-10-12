import { ResponsiveContainer, AreaChart, Area, XAxis, YAxis, Tooltip, CartesianGrid } from 'recharts';
import type { AutomationRun } from '../types';
import { format } from 'date-fns';

interface RunPerformanceChartProps {
  runs: AutomationRun[];
}

const formatLabel = (date: string) => format(new Date(date), 'MMM d');

export const RunPerformanceChart = ({ runs }: RunPerformanceChartProps) => {
  const data = runs
    .slice()
    .reverse()
    .slice(0, 10)
    .map((run) => ({
      date: formatLabel(run.started_at),
      duration: run.finished_at
        ? (new Date(run.finished_at).getTime() - new Date(run.started_at).getTime()) / 60000
        : 0,
      status: run.status,
    }))
    .reverse();

  if (!data.length) {
    return (
      <div className="flex h-64 items-center justify-center rounded-2xl border border-slate-800 bg-slate-900/40 text-sm text-slate-500">
        Run the workflow to populate performance insights.
      </div>
    );
  }

  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6">
      <h3 className="text-lg font-semibold text-white">Runtime trends</h3>
      <p className="mt-1 text-sm text-slate-400">Visualize execution time for the 10 most recent runs.</p>
      <div className="mt-6 h-64">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={data} margin={{ left: 0, right: 0, top: 10, bottom: 0 }}>
            <defs>
              <linearGradient id="colorDuration" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#a855f7" stopOpacity={0.8} />
                <stop offset="95%" stopColor="#6366f1" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" />
            <XAxis dataKey="date" stroke="#94a3b8" />
            <YAxis stroke="#94a3b8" unit="m" />
            <Tooltip
              contentStyle={{
                backgroundColor: '#0f172a',
                borderColor: '#312e81',
                borderRadius: '12px',
                color: '#e2e8f0',
              }}
              formatter={(value: number, key) =>
                key === 'duration' ? [`${value.toFixed(1)} minutes`, 'Duration'] : [value, '']
              }
            />
            <Area type="monotone" dataKey="duration" stroke="#a855f7" fillOpacity={1} fill="url(#colorDuration)" />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};
