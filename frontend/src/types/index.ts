export type Language = 'kn' | 'en';

export type UrgencyLevel = 'low' | 'medium' | 'high' | 'critical';

export type ComplaintStatus = 'registered' | 'in_progress' | 'resolved' | 'rejected';

export interface Department {
  id: string;
  name: string;
  name_kn: string;
  description?: string;
}

export interface Category {
  id: string;
  department_id: string;
  name: string;
  name_kn: string;
}

export interface DuplicateInfo {
  is_duplicate: boolean;
  cluster_id?: string | null;
  canonical_complaint_id?: string | null;
  similarity_score?: number | null;
  matched_count?: number;
}

export interface ComplaintAnalysis {
  predicted_department: string;
  predicted_department_kn?: string;
  predicted_category: string;
  predicted_category_kn?: string;
  urgency: UrgencyLevel;
  urgency_confidence: number;
  duplicate_info: DuplicateInfo;
  summary_kn?: string | null;
  summary_en: string;
  model_name: string;
  inference_latency_ms: number;
}

export interface ComplaintSubmissionPayload {
  complaint_text: string;
  language?: Language;
  ward?: string;
  area?: string;
  address?: string;
  duration?: string;
}

export interface Complaint {
  id: string;
  tracking_id: string;
  complaint_text: string;
  language: Language;
  department_id?: string | null;
  category_id?: string | null;
  urgency: UrgencyLevel;
  status: ComplaintStatus;
  ward?: string | null;
  area?: string | null;
  address?: string | null;
  summary_kn?: string | null;
  summary_en?: string | null;
  created_at: string;
  updated_at: string;
  analysis?: ComplaintAnalysis;
}

export interface TrackingStep {
  status: ComplaintStatus;
  label_kn: string;
  label_en: string;
  date?: string;
  completed: boolean;
  current: boolean;
}
