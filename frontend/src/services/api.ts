import type {
  GeneratePresentationInput,
  GenerationTask,
  PresentationDetail,
  PresentationSummary,
  SlideItem,
  TemplateItem,
  UserProfile,
} from '../types';

const API_BASE = import.meta.env.VITE_API_BASE_URL || '/api/v1';

class ApiClient {
  private accessToken: string | null = localStorage.getItem('access_token');

  setToken(token: string | null) {
    this.accessToken = token;
    if (token) {
      localStorage.setItem('access_token', token);
    } else {
      localStorage.removeItem('access_token');
    }
  }

  getToken() {
    return this.accessToken;
  }

  private async request<T>(path: string, options: RequestInit = {}): Promise<T> {
    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
      ...(options.headers as Record<string, string> | undefined),
    };
    if (this.accessToken) {
      headers['Authorization'] = `Bearer ${this.accessToken}`;
    }

    const res = await fetch(`${API_BASE}${path}`, {
      ...options,
      headers,
    });

    if (!res.ok) {
      let detail = `Xatolik (${res.status})`;
      try {
        const err = await res.json();
        detail = err.detail || detail;
      } catch {
        // ignore JSON parse errors
      }
      throw new Error(detail);
    }

    if (res.status === 204) {
      return undefined as T;
    }
    return res.json() as Promise<T>;
  }

  async authTelegram(initData: string): Promise<{ access_token: string; refresh_token: string }> {
    const data = await this.request<{ access_token: string; refresh_token: string }>('/auth/telegram', {
      method: 'POST',
      body: JSON.stringify({ init_data: initData }),
    });
    this.setToken(data.access_token);
    localStorage.setItem('refresh_token', data.refresh_token);
    return data;
  }

  getMe(): Promise<UserProfile> {
    return this.request<UserProfile>('/users/me');
  }

  getTemplates(category?: string): Promise<TemplateItem[]> {
    const q = category ? `?category=${encodeURIComponent(category)}` : '';
    return this.request<TemplateItem[]>(`/templates${q}`);
  }

  generatePresentation(
    payload: GeneratePresentationInput
  ): Promise<{ presentation: PresentationDetail; task: GenerationTask }> {
    return this.request('/presentations/generate', {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  }

  getPresentations(): Promise<PresentationSummary[]> {
    return this.request<PresentationSummary[]>('/presentations');
  }

  getPresentation(id: string): Promise<PresentationDetail> {
    return this.request<PresentationDetail>(`/presentations/${id}`);
  }

  deletePresentation(id: string): Promise<void> {
    return this.request<void>(`/presentations/${id}`, { method: 'DELETE' });
  }

  updateSlide(
    presentationId: string,
    slideId: string,
    payload: Partial<Pick<SlideItem, 'title' | 'content' | 'bullet_points' | 'speaker_notes' | 'layout_type'>>
  ): Promise<SlideItem> {
    return this.request<SlideItem>(`/presentations/${presentationId}/slides/${slideId}`, {
      method: 'PATCH',
      body: JSON.stringify(payload),
    });
  }

  addSlide(
    presentationId: string,
    payload: { title: string; content?: string; bullet_points?: string[] }
  ): Promise<SlideItem> {
    return this.request<SlideItem>(`/presentations/${presentationId}/slides`, {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  }

  deleteSlide(presentationId: string, slideId: string): Promise<void> {
    return this.request<void>(`/presentations/${presentationId}/slides/${slideId}`, {
      method: 'DELETE',
    });
  }

  exportPptx(presentationId: string): Promise<PresentationSummary> {
    return this.request<PresentationSummary>(`/presentations/${presentationId}/export/pptx`, {
      method: 'POST',
    });
  }

  async downloadPptx(presentationId: string, filename: string): Promise<void> {
    const res = await fetch(`${API_BASE}/presentations/${presentationId}/download/pptx`, {
      headers: this.accessToken ? { Authorization: `Bearer ${this.accessToken}` } : {},
    });
    if (!res.ok) {
      throw new Error('Faylni yuklab olishda xatolik yuz berdi.');
    }
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${filename}.pptx`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  }

  getWallet(): Promise<{ balance: string; bonus_balance: string; currency: string }> {
    return this.request('/wallet');
  }

  getTransactions(): Promise<
    Array<{ id: string; amount: string; tx_type: string; status: string; provider: string; description: string; created_at: string }>
  > {
    return this.request('/wallet/transactions');
  }

  redeemPromoCode(code: string): Promise<{ message: string; bonus_added: string; new_bonus_balance: string }> {
    return this.request('/wallet/promo-code', {
      method: 'POST',
      body: JSON.stringify({ code }),
    });
  }

  createInvoice(
    provider: 'click' | 'payme',
    amount_uzs: number
  ): Promise<{ transaction_id: string; status: string; test_mode: boolean; checkout_url: string | null; message: string }> {
    return this.request('/payments/create-invoice', {
      method: 'POST',
      body: JSON.stringify({ provider, amount_uzs }),
    });
  }

  getTariffs(): Promise<
    Array<{ id: string; code: string; name_uz: string; price_uzs: string; monthly_presentations: number; features_uz: string[] }>
  > {
    return this.request('/tariffs');
  }

  getReferralStats(): Promise<{ referral_code: string; referred_users_count: number; bonus_per_referral_uzs: number }> {
    return this.request('/referrals/stats');
  }

  generateDefenseSpeech(payload: { topic: string; work_type: string; language: string }): Promise<{ speech_text: string }> {
    return this.request('/academic/defense-speech', { method: 'POST', body: JSON.stringify(payload) });
  }

  generateDefenseQA(payload: { topic: string; work_type: string; language: string }): Promise<{
    questions_and_answers: Array<{ question: string; answer: string }>;
  }> {
    return this.request('/academic/defense-qa', { method: 'POST', body: JSON.stringify(payload) });
  }

  generateLiteratureList(payload: { topic: string; language: string }): Promise<{ references: string[] }> {
    return this.request('/academic/literature-list', { method: 'POST', body: JSON.stringify(payload) });
  }

  rewriteText(payload: { text: string; mode: string; language: string }): Promise<{ result_text: string }> {
    return this.request('/assistant/rewrite', { method: 'POST', body: JSON.stringify(payload) });
  }

  async downloadDocx(endpoint: '/documents/titul' | '/documents/objektivka', body: object, filename: string): Promise<void> {
    const res = await fetch(`${API_BASE}${endpoint}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        ...(this.accessToken ? { Authorization: `Bearer ${this.accessToken}` } : {}),
      },
      body: JSON.stringify(body),
    });
    if (!res.ok) throw new Error('Hujjat yaratishda xatolik.');
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  }
}

export const api = new ApiClient();
