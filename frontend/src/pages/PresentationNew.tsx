import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Loader2, Sparkles } from 'lucide-react';
import { api } from '../services/api';
import type { GeneratePresentationInput, TemplateItem } from '../types';

export const PresentationNew: React.FC = () => {
  const navigate = useNavigate();
  const [templates, setTemplates] = useState<TemplateItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [form, setForm] = useState<GeneratePresentationInput>({
    topic: '',
    presentation_type: 'business',
    language: 'uz',
    slide_count: 10,
    template_code: 'modern_blue',
    slide_aspect_ratio: '16:9',
    audience_type: 'umumiy',
    text_complexity: 'medium',
    include_images: true,
    include_charts: false,
    include_references: true,
  });

  useEffect(() => {
    api.getTemplates().then(setTemplates).catch(() => {});
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!form.topic.trim()) {
      setError("Iltimos, taqdimot mavzusini kiriting.");
      return;
    }
    setError(null);
    setLoading(true);
    try {
      const res = await api.generatePresentation(form);
      navigate(`/studio?id=${res.presentation.id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Taqdimot yaratishda xatolik yuz berdi.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-bold">AI Taqdimot yaratish</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
          Mavzu va parametrlarni belgilang — AI sizga tayyor slaydlar to‘plamini yaratadi.
        </p>
      </div>

      {error && (
        <div className="p-4 rounded-xl bg-red-50 dark:bg-red-950/50 border border-red-200 dark:border-red-800 text-red-700 dark:text-red-300 text-sm">
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-6 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-sm">
        <div>
          <label className="block text-sm font-medium mb-1.5">1. Taqdimot mavzusi *</label>
          <input
            type="text"
            required
            minLength={3}
            value={form.topic}
            onChange={(e) => setForm({ ...form, topic: e.target.value })}
            placeholder="Masalan: Sun'iy intellektning ta'limdagi o'rni"
            className="w-full px-4 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-transparent focus:ring-2 focus:ring-brand-500 outline-none"
          />
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium mb-1.5">2. Ish turi</label>
            <select
              value={form.presentation_type}
              onChange={(e) => setForm({ ...form, presentation_type: e.target.value })}
              className="w-full px-3 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900"
            >
              <option value="coursework">Kurs ishi</option>
              <option value="diploma">Diplom ishi</option>
              <option value="independent">Mustaqil ish</option>
              <option value="scientific">Ilmiy maqola</option>
              <option value="business">Biznes taqdimot</option>
              <option value="marketing">Marketing</option>
              <option value="lesson">Dars taqdimoti</option>
              <option value="other">Boshqa</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium mb-1.5">3. Til</label>
            <select
              value={form.language}
              onChange={(e) => setForm({ ...form, language: e.target.value })}
              className="w-full px-3 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900"
            >
              <option value="uz">O‘zbekcha (Lotin)</option>
              <option value="ru">Ruscha</option>
              <option value="en">Inglizcha</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium mb-1.5">4. Slaydlar soni: {form.slide_count}</label>
            <input
              type="range"
              min={5}
              max={50}
              value={form.slide_count}
              onChange={(e) => setForm({ ...form, slide_count: Number(e.target.value) })}
              className="w-full accent-brand-600"
            />
          </div>

          <div>
            <label className="block text-sm font-medium mb-1.5">5. Slayd o‘lchami</label>
            <select
              value={form.slide_aspect_ratio}
              onChange={(e) => setForm({ ...form, slide_aspect_ratio: e.target.value })}
              className="w-full px-3 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900"
            >
              <option value="16:9">16:9 (Keng ekran)</option>
              <option value="4:3">4:3 (Klassik)</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium mb-1.5">6. Auditoriya turi</label>
            <input
              type="text"
              value={form.audience_type}
              onChange={(e) => setForm({ ...form, audience_type: e.target.value })}
              placeholder="Talabalar, investorlar, o'quvchilar..."
              className="w-full px-3 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-transparent"
            />
          </div>

          <div>
            <label className="block text-sm font-medium mb-1.5">7. Matn murakkabligi</label>
            <select
              value={form.text_complexity}
              onChange={(e) => setForm({ ...form, text_complexity: e.target.value })}
              className="w-full px-3 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900"
            >
              <option value="simple">Sodda va tushunarli</option>
              <option value="medium">O‘rta (Standart)</option>
              <option value="academic">Akademik / Ilmiy</option>
            </select>
          </div>
        </div>

        {/* Templates */}
        <div>
          <label className="block text-sm font-medium mb-2">8. Dizayn shabloni ({templates.length} ta)</label>
          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-5 gap-2.5">
            {templates.map((tpl) => {
              const selected = form.template_code === tpl.code;
              return (
                <button
                  type="button"
                  key={tpl.id}
                  onClick={() => setForm({ ...form, template_code: tpl.code })}
                  className={`p-2.5 rounded-xl border text-left transition ${
                    selected
                      ? 'border-brand-600 ring-2 ring-brand-500/30'
                      : 'border-slate-200 dark:border-slate-700 hover:border-slate-400'
                  }`}
                >
                  <div
                    className="h-10 rounded-lg mb-2 flex items-center justify-end p-1.5"
                    style={{ backgroundColor: tpl.color_palette.title_bg }}
                  >
                    <span
                      className="w-3 h-3 rounded-full"
                      style={{ backgroundColor: tpl.color_palette.accent }}
                    />
                  </div>
                  <div className="text-xs font-semibold truncate">{tpl.name_uz}</div>
                </button>
              );
            })}
          </div>
        </div>

        {/* Options */}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 pt-2">
          <label className="flex items-center gap-2 text-sm cursor-pointer">
            <input
              type="checkbox"
              checked={form.include_images}
              onChange={(e) => setForm({ ...form, include_images: e.target.checked })}
              className="rounded accent-brand-600"
            />
            <span>Rasmlar tavsiyasi</span>
          </label>
          <label className="flex items-center gap-2 text-sm cursor-pointer">
            <input
              type="checkbox"
              checked={form.include_charts}
              onChange={(e) => setForm({ ...form, include_charts: e.target.checked })}
              className="rounded accent-brand-600"
            />
            <span>Grafik va diagramma</span>
          </label>
          <label className="flex items-center gap-2 text-sm cursor-pointer">
            <input
              type="checkbox"
              checked={form.include_references}
              onChange={(e) => setForm({ ...form, include_references: e.target.checked })}
              className="rounded accent-brand-600"
            />
            <span>Manbalar ro‘yxati</span>
          </label>
        </div>

        <button
          type="submit"
          disabled={loading}
          className="w-full py-3 rounded-xl bg-brand-600 hover:bg-brand-700 disabled:opacity-60 text-white font-semibold flex items-center justify-center gap-2 transition"
        >
          {loading ? (
            <>
              <Loader2 className="w-5 h-5 animate-spin" />
              <span>AI taqdimotni yaratmoqda...</span>
            </>
          ) : (
            <>
              <Sparkles className="w-5 h-5" />
              <span>Taqdimotni yaratish</span>
            </>
          )}
        </button>
      </form>
    </div>
  );
};
