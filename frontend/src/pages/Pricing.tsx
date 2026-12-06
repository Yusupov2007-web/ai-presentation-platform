import React, { useEffect, useState } from 'react';
import { Check } from 'lucide-react';
import { api } from '../services/api';

export const Pricing: React.FC = () => {
  const [tariffs, setTariffs] = useState<
    Array<{ id: string; code: string; name_uz: string; price_uzs: string; monthly_presentations: number; features_uz: string[] }>
  >([]);

  useEffect(() => {
    api.getTariffs().then(setTariffs).catch(() => {});
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Tariflar</h1>
        <p className="text-sm text-slate-500 mt-1">O‘zingizga mos obuna rejasini tanlang.</p>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {tariffs.map((t) => (
          <div
            key={t.id}
            className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 flex flex-col justify-between space-y-4"
          >
            <div>
              <h2 className="font-bold text-lg">{t.name_uz}</h2>
              <div className="text-2xl font-extrabold text-brand-600 mt-2">{t.price_uzs} UZS</div>
              <div className="text-xs text-slate-500 mt-1">Oyiga {t.monthly_presentations} ta taqdimot</div>
              <ul className="mt-4 space-y-2 text-sm">
                {t.features_uz.map((f, i) => (
                  <li key={i} className="flex items-start gap-2">
                    <Check className="w-4 h-4 text-emerald-500 shrink-0 mt-0.5" />
                    <span>{f}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
