import React, { useState } from 'react';
import { Loader2, Sparkles } from 'lucide-react';
import { api } from '../services/api';

export const Assistant: React.FC = () => {
  const [text, setText] = useState('');
  const [mode, setMode] = useState('academic');
  const [result, setResult] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!text.trim()) return;
    setLoading(true);
    try {
      const res = await api.rewriteText({ text, mode, language: 'uz' });
      setResult(res.result_text);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-3xl space-y-6">
      <div className="flex items-center gap-2">
        <Sparkles className="w-6 h-6 text-brand-600" />
        <h1 className="text-2xl font-bold">AI Yordamchi</h1>
      </div>
      <form onSubmit={handleSubmit} className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 space-y-4">
        <select
          value={mode}
          onChange={(e) => setMode(e.target.value)}
          className="w-full px-3 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-sm"
        >
          <option value="academic">Ilmiy uslubga o‘tkazish</option>
          <option value="shorten">Qisqartirish</option>
          <option value="expand">Kengaytirish</option>
          <option value="grammar">Imlo xatolarini tuzatish</option>
          <option value="intro">Kirish yozish</option>
          <option value="conclusion">Xulosa yozish</option>
        </select>
        <textarea
          rows={5}
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="Matnni kiriting..."
          className="w-full px-3 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-transparent text-sm"
        />
        <button
          type="submit"
          disabled={loading}
          className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-brand-600 text-white text-sm font-semibold"
        >
          {loading && <Loader2 className="w-4 h-4 animate-spin" />}
          <span>Qayta ishlash</span>
        </button>
      </form>
      {result && (
        <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 text-sm whitespace-pre-line">
          <h2 className="font-bold mb-2">Natija:</h2>
          {result}
        </div>
      )}
    </div>
  );
};
