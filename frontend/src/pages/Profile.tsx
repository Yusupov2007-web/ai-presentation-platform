import React from 'react';
import type { UserProfile } from '../types';

export const Profile: React.FC<{ user: UserProfile | null }> = ({ user }) => {
  if (!user) {
    return (
      <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 text-sm text-slate-500">
        Profil ma’lumotlarini ko‘rish uchun Telegram Mini App orqali kiring.
      </div>
    );
  }

  return (
    <div className="max-w-xl space-y-4">
      <h1 className="text-2xl font-bold">Profil</h1>
      <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 space-y-3 text-sm">
        <div className="flex justify-between py-2 border-b border-slate-100 dark:border-slate-800">
          <span className="text-slate-500">Ism</span>
          <span className="font-semibold">{user.first_name} {user.last_name ?? ''}</span>
        </div>
        <div className="flex justify-between py-2 border-b border-slate-100 dark:border-slate-800">
          <span className="text-slate-500">Username</span>
          <span className="font-semibold">{user.username ? `@${user.username}` : '—'}</span>
        </div>
        <div className="flex justify-between py-2 border-b border-slate-100 dark:border-slate-800">
          <span className="text-slate-500">Telegram ID</span>
          <span className="font-mono">{user.telegram_id}</span>
        </div>
        <div className="flex justify-between py-2 border-b border-slate-100 dark:border-slate-800">
          <span className="text-slate-500">Til</span>
          <span className="uppercase font-semibold">{user.language_code}</span>
        </div>
        <div className="flex justify-between py-2">
          <span className="text-slate-500">Rol</span>
          <span className="uppercase font-semibold">{user.role}</span>
        </div>
      </div>
    </div>
  );
};
