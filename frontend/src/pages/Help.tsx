import React from 'react';

export const Help: React.FC = () => {
  return (
    <div className="max-w-2xl space-y-4">
      <h1 className="text-2xl font-bold">Yordam va Qo‘llanma</h1>
      <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 space-y-3 text-sm leading-relaxed">
        <p>
          <strong>1. AI Taqdimot yaratish:</strong> Mavzu, til, slaydlar soni (5–50) va dizayn shablonini tanlang. Tizim avtomatik reja va slaydlar yaratib, `.pptx` fayl tayyorlaydi.
        </p>
        <p>
          <strong>2. Dizayn Studio:</strong> Yaratilgan har bir slaydning sarlavhasi, matni va punktlarini tahrirlab, yangilangan PPTX faylni yuklab olishingiz mumkin.
        </p>
      </div>
    </div>
  );
};
