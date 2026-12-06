export interface WalletSummary {
  balance: string;
  bonus_balance: string;
  currency: string;
}

export interface UserProfile {
  id: string;
  telegram_id: number;
  first_name: string;
  last_name: string | null;
  username: string | null;
  language_code: string;
  role: string;
  is_blocked: boolean;
  created_at: string;
  wallet: WalletSummary | null;
}

export interface TemplateItem {
  id: string;
  code: string;
  name_uz: string;
  name_ru: string;
  name_en: string;
  category: string;
  description_uz: string;
  color_palette: {
    background: string;
    surface: string;
    primary: string;
    secondary: string;
    accent: string;
    text_primary: string;
    text_secondary: string;
    title_bg: string;
    title_text: string;
  };
  font_family: {
    heading: string;
    body: string;
  };
  is_premium: boolean;
}

export interface SlideItem {
  id: string;
  presentation_id: string;
  slide_number: number;
  layout_type: string;
  title: string;
  content: string;
  bullet_points: string[];
  speaker_notes: string;
  image_prompt: string | null;
}

export interface PresentationSummary {
  id: string;
  title: string;
  topic: string;
  presentation_type: string;
  language: string;
  slide_count: number;
  slide_aspect_ratio: string;
  status: string;
  pptx_file_path: string | null;
  ai_provider_used: string | null;
  created_at: string;
  updated_at: string;
}

export interface PresentationDetail extends PresentationSummary {
  template_id: string | null;
  audience_type: string;
  text_complexity: string;
  include_images: boolean;
  include_charts: boolean;
  include_references: boolean;
  slides: SlideItem[];
}

export interface GenerationTask {
  id: string;
  target_id: string;
  task_type: string;
  status: string;
  progress_percent: number;
  current_step: string;
  error_message: string | null;
}

export interface GeneratePresentationInput {
  topic: string;
  presentation_type: string;
  language: string;
  slide_count: number;
  template_code?: string;
  slide_aspect_ratio: string;
  audience_type: string;
  text_complexity: string;
  include_images: boolean;
  include_charts: boolean;
  include_references: boolean;
}
