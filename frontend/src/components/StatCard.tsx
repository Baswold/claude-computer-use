interface StatCardProps {
  label: string;
  value: string;
  helper?: string;
}

export const StatCard = ({ label, value, helper }: StatCardProps) => (
  <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6 shadow-lg shadow-slate-900/40">
    <dt className="text-sm uppercase tracking-wide text-slate-400">{label}</dt>
    <dd className="mt-3 text-3xl font-semibold text-white">{value}</dd>
    {helper ? <p className="mt-2 text-sm text-slate-500">{helper}</p> : null}
  </div>
);
