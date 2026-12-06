import React, { useEffect, useState } from 'react';
import { BrowserRouter, Route, Routes } from 'react-router-dom';
import { AppShell } from './components/layout/AppShell';
import { useTelegram } from './hooks/useTelegram';
import { api } from './services/api';
import type { UserProfile } from './types';
import { Home } from './pages/Home';
import { PresentationNew } from './pages/PresentationNew';
import { DesignStudio } from './pages/DesignStudio';
import { Projects } from './pages/Projects';
import { Profile } from './pages/Profile';
import { Wallet } from './pages/Wallet';
import { Pricing } from './pages/Pricing';
import { Referral } from './pages/Referral';
import { Academic } from './pages/Academic';
import { Assistant } from './pages/Assistant';
import { Documents } from './pages/Documents';
import { Help } from './pages/Help';
import { ModulePlaceholder } from './pages/ModulePlaceholder';

export const App: React.FC = () => {
  const { initData, isDark, toggleTheme } = useTelegram();
  const [user, setUser] = useState<UserProfile | null>(null);

  useEffect(() => {
    const bootstrap = async () => {
      try {
        if (initData) {
          await api.authTelegram(initData);
        }
        if (api.getToken()) {
          const me = await api.getMe();
          setUser(me);
        }
      } catch {
        // User remains unauthenticated if outside Telegram without token
      }
    };
    bootstrap();
  }, [initData]);

  return (
    <BrowserRouter>
      <AppShell user={user} isDark={isDark} onToggleTheme={toggleTheme}>
        <Routes>
          <Route path="/" element={<Home user={user} />} />
          <Route path="/create" element={<PresentationNew />} />
          <Route path="/studio" element={<DesignStudio />} />
          <Route path="/projects" element={<Projects />} />
          <Route path="/profile" element={<Profile user={user} />} />
          <Route path="/wallet" element={<Wallet user={user} />} />
          <Route path="/help" element={<Help />} />
          <Route path="/academic" element={<Academic />} />
          <Route path="/assistant" element={<Assistant />} />
          <Route path="/documents" element={<Documents />} />
          <Route
            path="/media"
            element={
              <ModulePlaceholder
                title="Media Xizmatlari"
                description="AI rasm yaratish, matnni ovozga aylantirish (TTS) va taqdimotdan video tayyorlash."
                phase="Keyingi yangilanishda"
              />
            }
          />
          <Route
            path="/files"
            element={
              <ModulePlaceholder
                title="Fayllarim"
                description="Yaratilgan va yuklab olingan barcha PPTX, PDF va DOCX fayllar arxivi."
                phase="6-bosqichda ulanadi"
              />
            }
          />
          <Route path="/pricing" element={<Pricing />} />
          <Route path="/referral" element={<Referral />} />
        </Routes>
      </AppShell>
    </BrowserRouter>
  );
};

export default App;
