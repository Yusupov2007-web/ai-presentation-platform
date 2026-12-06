import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Download, Edit3, PlusCircle, Trash2 } from 'lucide-react';
import { api } from '../services/api';
import type { PresentationSummary } from '../types';

export const Projects: React.FC = () => {
  const [items, setItems] = useState<PresentationSummary[]>([]);
  const [loading, setLoading] = useState(true);

  const load = () => {
    setLoading(true);
    api
      .getPresentations()
      .then(setItems)
      .catch(() => {})
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const handleDelete = async (id: string) => {
    await api.deletePresentation(id);
    setItems((prev) => prev.filter((x) => x.id !== id));
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Mening loyihalarim</h1>
        <Link
          to="/create"
          className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-brand-600 text-white text-sm font-semibold"
        >
          <PlusCircle className="w-4 h-4" />
          <span>Yangi yaratish</span>
        </Link>
      </div>

      {loading ? (
        <div className="text-sm text-slate-500">Yuklanmoqda...</div>
      ) : items.length === 0 ? (
        <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-8 text-center text-sm text-slate-500">
          Hozircha loyihalar yo‘q. Birinchi taqdimotingizni yarating!
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {items.map((p) => (
            <div
              key={p.id}
              className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 flex flex-col justify-between gap-4"
            >
              <div>
                <h3 className="font-bold text-base">{p.title}</h3>
                <p className="text-xs text-slate-500 mt-1">
                  {p.slide_count} slayd • {p.presentation_type} • {p.language.toUpperCase()}
                </p>
              </div>
              <div className="flex items-center justify-between pt-2 border-t border-slate-100 dark:border-slate-800">
                <div className="flex items-center gap-2">
                  <Link
                    to={`/studio?id=${p.id}`}
                    className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg bg-slate-100 dark:bg-slate-800 text-xs font-medium"
                  >
                    <Edit3 className="w-3.5 h-3.5" />
                    <span>Tahrirlash</span>
                  </Link>
                  {p.pptx_file_path && (
                    <button
                      onClick={() => api.downloadPptx(p.id, p.title.slice(0, 40))}
                      className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg bg-brand-600 text-white text-xs font-medium"
                    >
                      <Download className="w-3.5 h-3.5" />
                      <span>PPTX</span>
                    </button>
                  )}
                </div>
                <button
                  onClick={() => handleDelete(p.id)}
                  className="p-1.5 text-slate-400 hover:text-red-500"
                  aria-label="O'chirish"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
