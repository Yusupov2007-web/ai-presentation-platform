import React, { useState } from 'react';
import { BookOpen, Loader2 } from 'lucide-react';
import { api } from '../services/api';

export const Academic: React.FC = () => {
  const [topic, setTopic] = useState('');
  const [workType, setWorkType] = useState('diplom ishi');
  const [loading, setLoading] = useState(false);
  const [speech, setSpeech] = useState('');
  const [qa, setQa] = useState<Array<{ question: string; answer: string }>>([]);
  const [refs, setRefs] = useState<string[]>([]);
  const [error, setError] = useState<string | null>(null);

  const runAction = async (kind: 'speech' | 'qa' | 'refs') => {
    if (!topic.trim()) return;
    setLoading(true);
    setError(null);
    try {
      if (kind === 'speech') {
        const res = await api.generateDefenseSpeech({ topic, work_type: workType, language: 'uz' });
        setSpeech(res.speech_text);
      } else if (kind === 'qa') {
        const res = await api.generateDefenseQA({ topic, work_type: workType, language: 'uz' });
        setQa(res.questions_and_answers);
      } else {
        const res = await api.generateLiteratureList({ topic, language: 'uz' });
        setRefs(res.references);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Xatolik yuz berdi');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-3xl space-y-6">
      <div className="flex items-center gap-2">
        <BookOpen className="w-6 h-6 text-brand-600" />
        <h1 className="text-2xl font-bold">Akademik Modul</h1>
      </div>

      <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 space-y-4">
        <input
          value={topic}
          onChange={(e) => setTopic(e.target.value)}
          placeholder="Ilmiy ish mavzusini kiriting..."
          className="w-full px-4 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-transparent text-sm"
        />
        <select
          value={workType}
          onChange={(e) => setWorkType(e.target.value)}
          className="w-full px-3 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-sm"
        >
          <option value="kurs ishi">Kurs ishi</option>
          <option value="diplom ishi">Diplom ishi</option>
          <option value="ilmiy maqola">Ilmiy maqola</option>
        </select>

        <div className="flex flex-wrap gap-2">
          <button onClick={() => runAction('speech')} disabled={loading} className="px-4 py-2 rounded-xl bg-brand-600 text-white text-sm font-semibold">
            Himoya nutqi
          </button>
          <button onClick={() => runAction('qa')} disabled={loading} className="px-4 py-2 rounded-xl bg-emerald-600 text-white text-sm font-semibold">
            Komissiya savollari
          </button>
          <button onClick={() => runAction('refs')} disabled={loading} className="px-4 py-2 rounded-xl bg-violet-600 text-white text-sm font-semibold">
            Adabiyotlar ro‘yxati
          </button>
        </div>
        {loading && <Loader2 className="w-5 h-5 animate-spin text-brand-600" />}
        {error && <div className="text-sm text-red-500">{error}</div>}
      </div>

      {speech && (
        <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 text-sm whitespace-pre-line">
          <h2 className="font-bold mb-2">Himoya nutqi matni</h2>
          {speech}
        </div>
      )}

      {qa.length > 0 && (
        <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 space-y-3 text-sm">
          <h2 className="font-bold">Ehtimoliy savollar va javoblar</h2>
          {qa.map((item, i) => (
            <div key={i} className="p-3 rounded-xl bg-slate-50 dark:bg-slate-800">
              <div className="font-semibold">{item.question}</div>
              <div className="text-slate-600 dark:text-slate-300 mt-1">{item.answer}</div>
            </div>
          ))}
        </div>
      )}

      {refs.length > 0 && (
        <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 space-y-2 text-sm">
          <h2 className="font-bold">Adabiyotlar ro‘yxati</h2>
          {refs.map((r, i) => (
            <div key={i}>{r}</div>
          ))}
        </div>
      )}
    </div>
  );
};
