import type { FormEvent } from 'react';
import { useState } from 'react';
import { useCreateWorkflow } from '../hooks/useProjects';
import type { StepType, WorkflowTrigger } from '../types';

interface WorkflowFormProps {
  projectId: number;
  onSuccess?: () => void;
}

const defaultStep = {
  name: '',
  description: '',
  order: 0,
  action_type: 'browser' as StepType,
  config: { value: '' } as Record<string, unknown>,
};

export const WorkflowForm = ({ projectId, onSuccess }: WorkflowFormProps) => {
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [trigger, setTrigger] = useState<WorkflowTrigger>('manual');
  const [steps, setSteps] = useState([defaultStep]);
  const mutation = useCreateWorkflow(projectId);

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    await mutation.mutateAsync({ name, description, trigger, steps });
    setName('');
    setDescription('');
    setTrigger('manual');
    setSteps([defaultStep]);
    onSuccess?.();
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      <div className="grid gap-4 md:grid-cols-2">
        <div>
          <label className="text-sm font-medium text-slate-200">Workflow name</label>
          <input
            className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-white focus:border-violet-500 focus:outline-none"
            value={name}
            onChange={(event) => setName(event.target.value)}
            required
          />
        </div>
        <div>
          <label className="text-sm font-medium text-slate-200">Trigger</label>
          <select
            className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-white focus:border-violet-500 focus:outline-none"
            value={trigger}
            onChange={(event) => setTrigger(event.target.value as WorkflowTrigger)}
          >
            <option value="manual">Manual</option>
            <option value="scheduled">Scheduled</option>
            <option value="event">Event</option>
          </select>
        </div>
      </div>
      <div>
        <label className="text-sm font-medium text-slate-200">Description</label>
        <textarea
          className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-white focus:border-violet-500 focus:outline-none"
          rows={4}
          value={description}
          onChange={(event) => setDescription(event.target.value)}
        />
      </div>
      <div className="space-y-4">
        <h4 className="text-sm font-semibold text-slate-300">Steps</h4>
        {steps.map((step, index) => (
          <div key={index} className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
            <div className="flex items-center justify-between">
              <span className="text-xs uppercase tracking-wide text-slate-500">Step {index + 1}</span>
              {steps.length > 1 ? (
                <button
                  type="button"
                  className="text-xs text-rose-300 hover:text-rose-200"
                  onClick={() => setSteps((prev) => prev.filter((_, i) => i !== index))}
                >
                  Remove
                </button>
              ) : null}
            </div>
            <div className="mt-3 grid gap-3 md:grid-cols-2">
              <input
                className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-white focus:border-violet-500 focus:outline-none"
                placeholder="Step name"
                value={step.name}
                onChange={(event) =>
                  setSteps((prev) =>
                    prev.map((item, i) => (i === index ? { ...item, name: event.target.value } : item))
                  )
                }
                required
              />
              <select
                className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-white focus:border-violet-500 focus:outline-none"
                value={step.action_type}
                onChange={(event) =>
                  setSteps((prev) =>
                    prev.map((item, i) =>
                      i === index ? { ...item, action_type: event.target.value as StepType } : item
                    )
                  )
                }
              >
                <option value="browser">Browser</option>
                <option value="command">Command</option>
                <option value="api">API</option>
                <option value="human">Human in the loop</option>
              </select>
              <input
                className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-white focus:border-violet-500 focus:outline-none md:col-span-2"
                placeholder="Description"
                value={step.description}
                onChange={(event) =>
                  setSteps((prev) =>
                    prev.map((item, i) => (i === index ? { ...item, description: event.target.value } : item))
                  )
                }
              />
              <input
                type="number"
                min={0}
                className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-white focus:border-violet-500 focus:outline-none"
                value={step.order}
                onChange={(event) =>
                  setSteps((prev) =>
                    prev.map((item, i) => (i === index ? { ...item, order: Number(event.target.value) } : item))
                  )
                }
              />
              <input
                className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-white focus:border-violet-500 focus:outline-none"
                placeholder="Primary configuration value"
                value={String(step.config?.value ?? '')}
                onChange={(event) =>
                  setSteps((prev) =>
                    prev.map((item, i) =>
                      i === index
                        ? {
                            ...item,
                            config: { ...item.config, value: event.target.value },
                          }
                        : item
                    )
                  )
                }
              />
            </div>
          </div>
        ))}
        <button
          type="button"
          className="rounded-full border border-dashed border-violet-500/60 px-4 py-2 text-sm text-violet-200 hover:border-violet-400"
          onClick={() =>
            setSteps((prev) => [
              ...prev,
              { ...defaultStep, order: prev.length, config: { value: '' } },
            ])
          }
        >
          Add step
        </button>
      </div>
      <button
        type="submit"
        className="w-full rounded-full bg-violet-600 px-4 py-2 font-semibold text-white shadow-lg shadow-violet-500/30 transition hover:bg-violet-500"
        disabled={mutation.isPending}
      >
        {mutation.isPending ? 'Creating...' : 'Create workflow'}
      </button>
    </form>
  );
};
