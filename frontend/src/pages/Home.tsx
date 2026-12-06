import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, BookOpen, FileText, FolderKanban, LayoutTemplate, PlusCircle, Sparkles } from 'lucide-react';
import { api } from '../services/api';
import type { PresentationSummary, UserProfile } from '../types';

interface HomeProps {
  user: UserProfile | null;
}

export const Home: React.FC<HomeProps> = ({ user }) => {
  const [recent, setRecent] = useState<PresentationSummary[]>([]);

  useEffect(() => {
    if (api.getToken()) {
      api.getPresentations().then((items) => setRecent(items.slice(0, 4))).catch(() => {});
    }
  }, [user]);

  const cards = [
    {
      to: '/create',
      title: 'AI Taqdimot yaratish',
      desc: '5–50 slaydli professional PowerPoint va PDF taqdimotlar',
      icon: PlusCircle,
      color: 'bg-blue-600',
    },
    {
      to: '/academic',
      title: 'Akademik slayd',
      desc: 'Kurs ishi, diplom ishi va himoya nutqi moduli',
      icon: BookOpen,
      color: 'bg-emerald-600',
    },
    {
      to: '/studio',
      title: 'Dizayn Studio',
      desc: 'Slaydlarni tahrirlash, shablon va ranglarni moslash',
      icon: LayoutTemplate,
      color: 'bg-violet-600',
    },
    {
      to: '/documents',
      title: 'Hujjatlar & PDF',
      desc: 'Titul varag‘i, Ob’yektivka, PDF birlashtirish',
      icon: FileText,
      color: 'bg-amber-600',
    },
  ];

  return (
    <div className="space-y-8">
      {/* Hero */}
      <section className="rounded-2xl bg-gradient-to-br from-brand-600 to-indigo-700 text-white p-6 md:p-8 shadow-lg">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white/15 text-xs font-medium mb-4">
          <Sparkles className="w-3.5 h-3.5" />
          <span>AI Taqdimot Platformasi</span>
        </div>
        <h1 className="text-2xl md:text-3xl font-bold leading-tight">
          Salom{user ? `, ${user.first_name}` : ''}! Bir necha soniyada professional taqdimot yarating
        </h1>
        <p className="mt-2 text-sm md:text-base text-blue-100 max-w-2xl">
          Mavzuni kiriting — sun’iy intellekt reja, matn, dizayn va ma’ruzachi nutqini tayyorlab, tayyor PPTX faylni taqdim etadi.
        </p>
        <div className="mt-6 flex flex-wrap gap-3">
          <Link
            to="/create"
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-white text-brand-700 font-semibold text-sm hover:bg-blue-50 transition"
          >
            <span>Yangi taqdimot yaratish</span>
            <ArrowRight className="w-4 h-4" />
          </Link>
          <Link
            to="/projects"
            className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-white/15 text-white font-medium text-sm hover:bg-white/25 transition"
          >
            <FolderKanban className="w-4 h-4" />
            <span>Mening loyihalarim</span>
          </Link>
        </div>
      </section>

      {/* Quick Actions */}
      <section>
        <h2 className="text-lg font-bold mb-4">Asosiy xizmatlar</h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {cards.map((c) => {
            const Icon = c.icon;
            return (
              <Link
                key={c.to}
                to={c.to}
                className="group rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 hover:border-brand-500 transition shadow-sm"
              >
                <div className={`w-10 h-10 rounded-xl ${c.color} text-white flex items-center justify-center mb-4`}>
                  <Icon className="w-5 h-5" />
                </div>
                <h3 className="font-semibold text-base group-hover:text-brand-600 transition">{c.title}</h3>
                <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">{c.desc}</p>
              </Link>
            );
          })}
        </div>
      </section>

      {/* Recent Projects */}
      {recent.length > 0 && (
        <section>
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-bold">Oxirgi loyihalar</h2>
            <Link to="/projects" className="text-sm text-brand-600 font-medium hover:underline">
              Barchasi
            </Link>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {recent.map((p) => (
              <Link
                key={p.id}
                to={`/studio?id=${p.id}`}
                className="rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 hover:border-brand-500 transition flex items-center justify-between"
              >
                <div className="min-w-0 pr-4">
                  <h3 className="font-semibold truncate">{p.title}</h3>
                  <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
                    {p.slide_count} ta slayd • {p.language.toUpperCase()} • {p.slide_aspect_ratio}
                  </p>
                </div>
                <span className="px-2.5 py-1 rounded-full text-xs font-medium bg-emerald-50 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-400">
                  {p.status}
                </span>
              </Link>
            ))}
          </div>
        </section>
      )}
    </div>
  );
};
