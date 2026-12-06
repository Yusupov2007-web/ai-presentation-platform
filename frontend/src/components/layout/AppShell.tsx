import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import {
  BookOpen,
  FileText,
  FolderKanban,
  HelpCircle,
  Home,
  LayoutTemplate,
  Moon,
  PlusCircle,
  Sparkles,
  Sun,
  User,
  Wallet,
} from 'lucide-react';
import type { UserProfile } from '../../types';

interface AppShellProps {
  children: React.ReactNode;
  user: UserProfile | null;
  isDark: boolean;
  onToggleTheme: () => void;
}

const NAV_ITEMS = [
  { to: '/', label: 'Bosh sahifa', icon: Home },
  { to: '/create', label: 'AI Taqdimot', icon: PlusCircle },
  { to: '/academic', label: 'Akademik', icon: BookOpen },
  { to: '/studio', label: 'Dizayn Studio', icon: LayoutTemplate },
  { to: '/projects', label: 'Loyihalarim', icon: FolderKanban },
  { to: '/assistant', label: 'AI Yordamchi', icon: Sparkles },
  { to: '/documents', label: 'Hujjatlar', icon: FileText },
  { to: '/wallet', label: 'Balans', icon: Wallet },
  { to: '/profile', label: 'Profil', icon: User },
  { to: '/help', label: 'Yordam', icon: HelpCircle },
];

export const AppShell: React.FC<AppShellProps> = ({ children, user, isDark, onToggleTheme }) => {
  const location = useLocation();

  return (
    <div className="min-h-screen flex flex-col md:flex-row bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100">
      {/* Desktop Sidebar */}
      <aside className="hidden md:flex md:w-64 md:flex-col border-r border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4">
        <div className="flex items-center justify-between mb-6 px-2">
          <div className="flex items-center gap-2 font-bold text-lg text-brand-600 dark:text-brand-500">
            <Sparkles className="w-5 h-5" />
            <span>AI Taqdimot</span>
          </div>
          <button
            onClick={onToggleTheme}
            className="p-2 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800"
            aria-label="Mavzuni almashtirish"
          >
            {isDark ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
          </button>
        </div>

        <nav className="flex-1 space-y-1">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const active = location.pathname === item.to;
            return (
              <Link
                key={item.to}
                to={item.to}
                className={`flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition ${
                  active
                    ? 'bg-brand-600 text-white shadow-sm'
                    : 'text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800'
                }`}
              >
                <Icon className="w-4 h-4" />
                <span>{item.label}</span>
              </Link>
            );
          })}
        </nav>

        {user && (
          <div className="mt-4 p-3 rounded-xl bg-slate-100 dark:bg-slate-800 text-xs">
            <div className="font-semibold truncate">{user.first_name}</div>
            <div className="text-slate-500 dark:text-slate-400 mt-0.5">
              Balans: {user.wallet?.balance ?? '0.00'} {user.wallet?.currency ?? 'UZS'}
            </div>
          </div>
        )}
      </aside>

      {/* Mobile Header */}
      <header className="md:hidden sticky top-0 z-20 flex items-center justify-between px-4 py-3 border-b border-slate-200 dark:border-slate-800 bg-white/90 dark:bg-slate-900/90 backdrop-blur">
        <Link to="/" className="flex items-center gap-2 font-bold text-base text-brand-600 dark:text-brand-500">
          <Sparkles className="w-5 h-5" />
          <span>AI Taqdimot</span>
        </Link>
        <div className="flex items-center gap-2">
          {user && (
            <Link
              to="/wallet"
              className="px-2.5 py-1 rounded-full text-xs font-semibold bg-brand-50 dark:bg-slate-800 text-brand-700 dark:text-brand-500"
            >
              {user.wallet?.balance ?? '0'} UZS
            </Link>
          )}
          <button
            onClick={onToggleTheme}
            className="p-2 rounded-lg bg-slate-100 dark:bg-slate-800"
            aria-label="Mavzu"
          >
            {isDark ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
          </button>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 p-4 md:p-8 pb-24 md:pb-8 max-w-6xl w-full mx-auto">{children}</main>

      {/* Mobile Bottom Navigation */}
      <nav className="md:hidden fixed bottom-0 inset-x-0 z-20 flex items-center justify-around border-t border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 py-2">
        {[
          { to: '/', label: 'Asosiy', icon: Home },
          { to: '/create', label: 'Yaratish', icon: PlusCircle },
          { to: '/projects', label: 'Loyihalar', icon: FolderKanban },
          { to: '/wallet', label: 'Balans', icon: Wallet },
          { to: '/profile', label: 'Profil', icon: User },
        ].map((item) => {
          const Icon = item.icon;
          const active = location.pathname === item.to;
          return (
            <Link
              key={item.to}
              to={item.to}
              className={`flex flex-col items-center gap-0.5 text-[11px] font-medium ${
                active ? 'text-brand-600 dark:text-brand-500' : 'text-slate-500 dark:text-slate-400'
              }`}
            >
              <Icon className="w-5 h-5" />
              <span>{item.label}</span>
            </Link>
          );
        })}
      </nav>
    </div>
  );
};
