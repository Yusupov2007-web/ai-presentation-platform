import React, { useEffect, useState } from 'react';
import { Gift, Wallet as WalletIcon } from 'lucide-react';
import { api } from '../services/api';
import type { UserProfile } from '../types';

export const Wallet: React.FC<{ user: UserProfile | null }> = ({ user }) => {
  const [balance, setBalance] = useState(user?.wallet?.balance ?? '0.00');
  const [bonus, setBonus] = useState(user?.wallet?.bonus_balance ?? '0.00');
  const [promoCode, setPromoCode] = useState('');
  const [amount, setAmount] = useState(20000);
  const [provider, setProvider] = useState<'click' | 'payme'>('click');
  const [notice, setNotice] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [transactions, setTransactions] = useState<
    Array<{ id: string; amount: string; tx_type: string; status: string; provider: string; description: string }>
  >([]);

  const refreshWallet = () => {
    if (!api.getToken()) return;
    api
      .getWallet()
      .then((w) => {
        setBalance(w.balance);
        setBonus(w.bonus_balance);
      })
      .catch(() => {});
    api.getTransactions().then(setTransactions).catch(() => {});
  };

  useEffect(() => {
    refreshWallet();
  }, [user]);

  const handlePromo = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setNotice(null);
    try {
      const res = await api.redeemPromoCode(promoCode);
      setNotice(`${res.message} (+${res.bonus_added} UZS)`);
      setPromoCode('');
      refreshWallet();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Promo-kod xatoligi');
    }
  };

  const handleTopUp = async () => {
    setError(null);
    setNotice(null);
    try {
      const res = await api.createInvoice(provider, amount);
      if (res.checkout_url) {
        window.open(res.checkout_url, '_blank');
      } else {
        setNotice(res.message);
      }
      refreshWallet();
    } catch (err) {
      setError(err instanceof Error ? err.message : "To'lov yaratishda xatolik");
    }
  };

  return (
    <div className="max-w-2xl space-y-6">
      <h1 className="text-2xl font-bold">Balans va Hamyon</h1>

      <div className="rounded-2xl bg-gradient-to-br from-slate-900 to-slate-800 text-white p-6 shadow-md space-y-3">
        <div className="flex items-center justify-between">
          <span className="text-sm text-slate-300">Asosiy balans</span>
          <WalletIcon className="w-5 h-5 text-brand-500" />
        </div>
        <div className="text-3xl font-bold">{balance} UZS</div>
        <div className="text-xs text-slate-400">Bonus balans: {bonus} UZS</div>
      </div>

      {notice && (
        <div className="p-3.5 rounded-xl bg-emerald-50 dark:bg-emerald-950/50 border border-emerald-200 dark:border-emerald-800 text-sm text-emerald-700 dark:text-emerald-300">
          {notice}
        </div>
      )}
      {error && (
        <div className="p-3.5 rounded-xl bg-red-50 dark:bg-red-950/50 border border-red-200 dark:border-red-800 text-sm text-red-700 dark:text-red-300">
          {error}
        </div>
      )}

      {/* Top Up */}
      <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 space-y-4">
        <h2 className="font-semibold text-base">Hisobni to‘ldirish</h2>
        <div className="grid grid-cols-2 gap-3">
          <button
            type="button"
            onClick={() => setProvider('click')}
            className={`py-2.5 rounded-xl border text-sm font-semibold ${
              provider === 'click' ? 'border-brand-600 bg-brand-50 dark:bg-slate-800' : 'border-slate-200 dark:border-slate-700'
            }`}
          >
            Click
          </button>
          <button
            type="button"
            onClick={() => setProvider('payme')}
            className={`py-2.5 rounded-xl border text-sm font-semibold ${
              provider === 'payme' ? 'border-brand-600 bg-brand-50 dark:bg-slate-800' : 'border-slate-200 dark:border-slate-700'
            }`}
          >
            Payme
          </button>
        </div>
        <input
          type="number"
          min={2000}
          step={1000}
          value={amount}
          onChange={(e) => setAmount(Number(e.target.value))}
          className="w-full px-3 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-transparent text-sm"
        />
        <button
          type="button"
          onClick={handleTopUp}
          className="w-full py-2.5 rounded-xl bg-brand-600 hover:bg-brand-700 text-white text-sm font-semibold"
        >
          To‘lov hisobini yaratish
        </button>
      </div>

      {/* Promo Code */}
      <form onSubmit={handlePromo} className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 space-y-3">
        <div className="flex items-center gap-2 font-semibold text-base">
          <Gift className="w-4 h-4 text-brand-600" />
          <span>Promo-kod faollashtirish</span>
        </div>
        <div className="flex gap-2">
          <input
            value={promoCode}
            onChange={(e) => setPromoCode(e.target.value)}
            placeholder="Masalan: START2026"
            className="flex-1 px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-transparent text-sm uppercase"
          />
          <button
            type="submit"
            className="px-4 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-sm font-semibold"
          >
            Faollashtirish
          </button>
        </div>
      </form>

      {/* Transactions */}
      {transactions.length > 0 && (
        <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 space-y-3">
          <h2 className="font-semibold text-base">Tranzaksiyalar tarixi</h2>
          <div className="divide-y divide-slate-100 dark:divide-slate-800 text-sm">
            {transactions.map((t) => (
              <div key={t.id} className="py-2.5 flex items-center justify-between">
                <div>
                  <div className="font-medium">{t.description}</div>
                  <div className="text-xs text-slate-500">
                    {t.provider} • {t.status}
                  </div>
                </div>
                <div className="font-semibold">{t.amount} UZS</div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
