import type { FormEvent } from 'react';
import { useState } from 'react';
import { useCreateRun } from '../hooks/useProjects';

interface RunTriggerFormProps {
  workflowId: number;
  onSuccess?: () => void;
}

export const RunTriggerForm = ({ workflowId, onSuccess }: RunTriggerFormProps) => {
  const [triggeredBy, setTriggeredBy] = useState('operator');
  const [notes, setNotes] = useState('Ad-hoc run');
  const mutation = useCreateRun(workflowId);

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    await mutation.mutateAsync({ triggered_by: triggeredBy, notes });
    onSuccess?.();
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label className="text-sm font-medium text-slate-200">Triggered by</label>
        <input
          className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-white focus:border-violet-500 focus:outline-none"
          value={triggeredBy}
          onChange={(event) => setTriggeredBy(event.target.value)}
          required
        />
      </div>
      <div>
        <label className="text-sm font-medium text-slate-200">Notes</label>
        <textarea
          className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-white focus:border-violet-500 focus:outline-none"
          rows={3}
          value={notes}
          onChange={(event) => setNotes(event.target.value)}
        />
      </div>
      <button
        type="submit"
        className="w-full rounded-full bg-emerald-600 px-4 py-2 font-semibold text-white shadow-lg shadow-emerald-500/30 transition hover:bg-emerald-500"
        disabled={mutation.isPending}
      >
        {mutation.isPending ? 'Starting...' : 'Start run'}
      </button>
    </form>
  );
};
