import React, { useEffect, useState } from 'react';
import { useSearchParams, Link } from 'react-router-dom';
import { Download, Loader2, Plus, Save, Trash2 } from 'lucide-react';
import { api } from '../services/api';
import type { PresentationDetail, SlideItem } from '../types';

export const DesignStudio: React.FC = () => {
  const [searchParams] = useSearchParams();
  const presentationId = searchParams.get('id');

  const [presentation, setPresentation] = useState<PresentationDetail | null>(null);
  const [activeSlideId, setActiveSlideId] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [editTitle, setEditTitle] = useState('');
  const [editContent, setEditContent] = useState('');
  const [editBullets, setEditBullets] = useState('');

  useEffect(() => {
    if (!presentationId) return;
    setLoading(true);
    api
      .getPresentation(presentationId)
      .then((data) => {
        setPresentation(data);
        if (data.slides.length > 0) {
          selectSlide(data.slides[0]);
        }
      })
      .catch((err) => setError(err instanceof Error ? err.message : 'Yuklashda xatolik'))
      .finally(() => setLoading(false));
  }, [presentationId]);

  const selectSlide = (s: SlideItem) => {
    setActiveSlideId(s.id);
    setEditTitle(s.title);
    setEditContent(s.content);
    setEditBullets(s.bullet_points.join('\n'));
  };

  if (!presentationId) {
    return (
      <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-8 text-center space-y-4">
        <h1 className="text-xl font-bold">Dizayn Studio</h1>
        <p className="text-sm text-slate-500">
          Tahrirlash uchun loyihalar ro‘yxatidan taqdimot tanlang yoki yangisini yarating.
        </p>
        <div className="flex justify-center gap-3">
          <Link to="/projects" className="px-4 py-2 rounded-xl bg-slate-100 dark:bg-slate-800 text-sm font-medium">
            Loyihalarim
          </Link>
          <Link to="/create" className="px-4 py-2 rounded-xl bg-brand-600 text-white text-sm font-medium">
            Yangi taqdimot
          </Link>
        </div>
      </div>
    );
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center py-20">
        <Loader2 className="w-8 h-8 animate-spin text-brand-600" />
      </div>
    );
  }

  if (!presentation) {
    return <div className="text-red-500 text-sm">{error || 'Taqdimot topilmadi.'}</div>;
  }

  const activeSlide = presentation.slides.find((s) => s.id === activeSlideId) || presentation.slides[0];

  const handleSaveSlide = async () => {
    if (!activeSlide) return;
    setSaving(true);
    try {
      const updated = await api.updateSlide(presentation.id, activeSlide.id, {
        title: editTitle,
        content: editContent,
        bullet_points: editBullets
          .split('\n')
          .map((l) => l.trim())
          .filter(Boolean),
      });
      setPresentation({
        ...presentation,
        slides: presentation.slides.map((s) => (s.id === updated.id ? updated : s)),
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Saqlashda xatolik');
    } finally {
      setSaving(false);
    }
  };

  const handleAddSlide = async () => {
    const added = await api.addSlide(presentation.id, {
      title: 'Yangi slayd',
      content: 'Slayd tavsifi',
      bullet_points: ['1-punkt', '2-punkt'],
    });
    const nextSlides = [...presentation.slides, added];
    setPresentation({ ...presentation, slides: nextSlides, slide_count: nextSlides.length });
    selectSlide(added);
  };

  const handleDeleteSlide = async (slideId: string) => {
    if (presentation.slides.length <= 1) return;
    await api.deleteSlide(presentation.id, slideId);
    const remaining = presentation.slides.filter((s) => s.id !== slideId);
    setPresentation({ ...presentation, slides: remaining, slide_count: remaining.length });
    if (remaining.length > 0) selectSlide(remaining[0]);
  };

  const handleExportAndDownload = async () => {
    setSaving(true);
    try {
      await api.exportPptx(presentation.id);
      await api.downloadPptx(presentation.id, presentation.title.slice(0, 40));
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold">{presentation.title}</h1>
          <p className="text-xs text-slate-500">
            {presentation.slides.length} ta slayd • {presentation.slide_aspect_ratio}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={handleAddSlide}
            className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 text-sm font-medium hover:bg-slate-100 dark:hover:bg-slate-800"
          >
            <Plus className="w-4 h-4" />
            <span>Slayd</span>
          </button>
          <button
            onClick={handleExportAndDownload}
            disabled={saving}
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-brand-600 hover:bg-brand-700 text-white text-sm font-semibold"
          >
            <Download className="w-4 h-4" />
            <span>PPTX Yuklash</span>
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        {/* Slide List */}
        <div className="lg:col-span-3 space-y-2 max-h-[65vh] overflow-y-auto pr-1">
          {presentation.slides.map((s, idx) => (
            <div
              key={s.id}
              onClick={() => selectSlide(s)}
              className={`p-3 rounded-xl border cursor-pointer transition flex items-start justify-between gap-2 ${
                activeSlide?.id === s.id
                  ? 'border-brand-600 bg-brand-50/50 dark:bg-slate-800'
                  : 'border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900'
              }`}
            >
              <div className="min-w-0">
                <div className="text-[11px] font-semibold text-slate-400">Slayd {idx + 1}</div>
                <div className="text-xs font-medium truncate">{s.title}</div>
              </div>
              {presentation.slides.length > 1 && (
                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    handleDeleteSlide(s.id);
                  }}
                  className="text-slate-400 hover:text-red-500 p-1"
                  aria-label="Slaydni o'chirish"
                >
                  <Trash2 className="w-3.5 h-3.5" />
                </button>
              )}
            </div>
          ))}
        </div>

        {/* Live Slide Preview + Editor */}
        {activeSlide && (
          <div className="lg:col-span-9 space-y-4">
            <div className="aspect-video rounded-2xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 p-6 md:p-10 shadow-sm flex flex-col justify-between">
              <div>
                <h2 className="text-xl md:text-2xl font-bold text-brand-700 dark:text-brand-500">{editTitle}</h2>
                {editContent && <p className="mt-2 text-sm text-slate-600 dark:text-slate-300">{editContent}</p>}
                <ul className="mt-4 space-y-2 text-sm">
                  {editBullets
                    .split('\n')
                    .filter(Boolean)
                    .map((b, i) => (
                      <li key={i} className="flex items-start gap-2">
                        <span className="text-brand-600 font-bold">•</span>
                        <span>{b}</span>
                      </li>
                    ))}
                </ul>
              </div>
              <div className="text-right text-xs text-slate-400">
                {presentation.title} | {activeSlide.slide_number} / {presentation.slides.length}
              </div>
            </div>

            <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 space-y-4">
              <div>
                <label className="block text-xs font-medium mb-1">Slayd sarlavhasi</label>
                <input
                  value={editTitle}
                  onChange={(e) => setEditTitle(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-transparent text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-medium mb-1">Asosiy izoh</label>
                <input
                  value={editContent}
                  onChange={(e) => setEditContent(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-transparent text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-medium mb-1">Punktlar (har bir qator alohida punkt)</label>
                <textarea
                  rows={4}
                  value={editBullets}
                  onChange={(e) => setEditBullets(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-transparent text-sm"
                />
              </div>
              <button
                onClick={handleSaveSlide}
                disabled={saving}
                className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-sm font-semibold"
              >
                <Save className="w-4 h-4" />
                <span>{saving ? 'Saqlanmoqda...' : 'O‘zgarishlarni saqlash'}</span>
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
