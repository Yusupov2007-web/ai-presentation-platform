import React, { useEffect, useState } from 'react';
import { Copy, Users } from 'lucide-react';
import { api } from '../services/api';

export const Referral: React.FC = () => {
  const [stats, setStats] = useState<{ referral_code: string; referred_users_count: number; bonus_per_referral_uzs: number } | null>(
    null
  );
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    if (api.getToken()) {
      api.getReferralStats().then(setStats).catch(() => {});
    }
  }, []);

  const link = stats ? `https://t.me/ai_taqdimot_bot?start=${stats.referral_code}` : '';

  const copyLink = () => {
    if (!link) return;
    navigator.clipboard.writeText(link);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="max-w-xl space-y-6">
      <h1 className="text-2xl font-bold">Referal dasturi</h1>
      <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 space-y-4">
        <div className="flex items-center gap-3">
          <Users className="w-6 h-6 text-brand-600" />
          <div>
            <div className="text-sm font-semibold">Taklif qilingan do‘stlar</div>
            <div className="text-2xl font-bold">{stats?.referred_users_count ?? 0}</div>
          </div>
        </div>
        {link && (
          <div className="flex gap-2">
            <input
              readOnly
              value={link}
              className="flex-1 px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-transparent text-xs font-mono"
            />
            <button
              onClick={copyLink}
              className="inline-flex items-center gap-1 px-3 py-2 rounded-xl bg-brand-600 text-white text-xs font-semibold"
            >
              <Copy className="w-3.5 h-3.5" />
              <span>{copied ? 'Nusxalandi' : 'Nusxalash'}</span>
            </button>
          </div>
        )}
      </div>
    </div>
  );
};
