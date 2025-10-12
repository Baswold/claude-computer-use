import type { FormEvent } from 'react';
import { useState } from 'react';
import { useCreateProject } from '../hooks/useProjects';

interface ProjectFormProps {
  onSuccess?: () => void;
}

export const ProjectForm = ({ onSuccess }: ProjectFormProps) => {
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [owner, setOwner] = useState('');
  const mutation = useCreateProject();

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    await mutation.mutateAsync({ name, description, owner });
    setName('');
    setDescription('');
    setOwner('');
    onSuccess?.();
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label className="text-sm font-medium text-slate-200">Project name</label>
        <input
          className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-white focus:border-violet-500 focus:outline-none"
          value={name}
          onChange={(event) => setName(event.target.value)}
          required
        />
      </div>
      <div>
        <label className="text-sm font-medium text-slate-200">Owner</label>
        <input
          className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-white focus:border-violet-500 focus:outline-none"
          value={owner}
          onChange={(event) => setOwner(event.target.value)}
          required
        />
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
      <button
        type="submit"
        className="w-full rounded-full bg-violet-600 px-4 py-2 font-semibold text-white shadow-lg shadow-violet-500/30 transition hover:bg-violet-500"
        disabled={mutation.isPending}
      >
        {mutation.isPending ? 'Creating...' : 'Create project'}
      </button>
    </form>
  );
};
