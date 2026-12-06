import React from 'react';
import { Link } from 'react-router-dom';

interface ModulePlaceholderProps {
  title: string;
  description: string;
  phase: string;
}

export const ModulePlaceholder: React.FC<ModulePlaceholderProps> = ({ title, description, phase }) => {
  return (
    <div className="max-w-xl rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 space-y-3">
      <span className="inline-block px-2.5 py-1 rounded-full text-xs font-semibold bg-amber-100 dark:bg-amber-950 text-amber-800 dark:text-amber-300">
        {phase}
      </span>
      <h1 className="text-xl font-bold">{title}</h1>
      <p className="text-sm text-slate-600 dark:text-slate-300">{description}</p>
      <Link to="/create" className="inline-block text-sm font-medium text-brand-600 hover:underline pt-1">
        AI Taqdimot yaratishga o‘tish →
      </Link>
    </div>
  );
};
