import React, { useState } from 'react';
import { Download, FileText } from 'lucide-react';
import { api } from '../services/api';

export const Documents: React.FC = () => {
  const [university, setUniversity] = useState('Toshkent Axborot Texnologiyalari Universiteti');
  const [faculty, setFaculty] = useState('Dasturiy injiniring fakulteti');
  const [workType, setWorkType] = useState('KURS ISHI');
  const [topic, setTopic] = useState('');
  const [studentName, setStudentName] = useState('');
  const [groupName, setGroupName] = useState('');
  const [supervisor, setSupervisor] = useState('');

  const handleTitul = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.downloadDocx(
      '/documents/titul',
      { university, faculty, work_type: workType, topic, student_name: studentName, group_name: groupName, supervisor },
      'titul_varagi.docx'
    );
  };

  return (
    <div className="max-w-2xl space-y-6">
      <div className="flex items-center gap-2">
        <FileText className="w-6 h-6 text-brand-600" />
        <h1 className="text-2xl font-bold">Hujjatlar (Titul varag‘i .docx)</h1>
      </div>

      <form onSubmit={handleTitul} className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 space-y-3 text-sm">
        <input
          required
          value={university}
          onChange={(e) => setUniversity(e.target.value)}
          placeholder="OTM nomi"
          className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-transparent"
        />
        <input
          required
          value={faculty}
          onChange={(e) => setFaculty(e.target.value)}
          placeholder="Fakultet nomi"
          className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-transparent"
        />
        <input
          required
          value={workType}
          onChange={(e) => setWorkType(e.target.value)}
          placeholder="Ish turi (KURS ISHI / DIPLOM ISHI)"
          className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-transparent"
        />
        <input
          required
          value={topic}
          onChange={(e) => setTopic(e.target.value)}
          placeholder="Mavzu"
          className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-transparent"
        />
        <div className="grid grid-cols-2 gap-3">
          <input
            required
            value={studentName}
            onChange={(e) => setStudentName(e.target.value)}
            placeholder="Talaba F.I.Sh."
            className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-transparent"
          />
          <input
            required
            value={groupName}
            onChange={(e) => setGroupName(e.target.value)}
            placeholder="Guruh (masalan: 210-22)"
            className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-transparent"
          />
        </div>
        <input
          required
          value={supervisor}
          onChange={(e) => setSupervisor(e.target.value)}
          placeholder="Ilmiy rahbar F.I.Sh."
          className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-transparent"
        />
        <button
          type="submit"
          className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-brand-600 text-white font-semibold"
        >
          <Download className="w-4 h-4" />
          <span>Titul varag‘ini yuklash (.docx)</span>
        </button>
      </form>
    </div>
  );
};
