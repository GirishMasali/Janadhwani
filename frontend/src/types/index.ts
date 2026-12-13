export type Language = 'kn' | 'en';

export type UrgencyLevel = 'low' | 'medium' | 'high' | 'critical';

export type ComplaintStatus =
  | 'submitted'
  | 'registered'
  | 'acknowledged'
  | 'in_progress'
  | 'escalated'
  | 'resolved'
  | 'closed'
  | 'rejected';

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
  extracted_ward?: string | null;
  extracted_area?: string | null;
}

export interface StatusHistoryItem {
  id: number;
  previous_status?: string | null;
  new_status: string;
  comment?: string | null;
  created_at: string;
}

export interface ComplaintFeedback {
  id: number;
  complaint_id: string;
  rating: number;
  comment?: string | null;
  created_at: string;
}

export interface ComplaintSubmissionPayload {
  complaint_text: string;
  language?: Language;
  ward?: string;
  area?: string;
  address?: string;
  duration?: string;
  citizen_name?: string;
  citizen_contact?: string;
}

export interface Complaint {
  id: string;
  tracking_id: string;
  complaint_text: string;
  language: Language;
  department_id?: string | number | null;
  department_code?: string | null;
  department_name_en?: string | null;
  department_name_kn?: string | null;
  category_id?: string | number | null;
  category_code?: string | null;
  category_name_en?: string | null;
  category_name_kn?: string | null;
  urgency: UrgencyLevel;
  status: ComplaintStatus;
  ward?: string | null;
  area?: string | null;
  address?: string | null;
  duration?: string | null;
  summary_kn?: string | null;
  summary_en?: string | null;
  created_at: string;
  updated_at: string;
  status_history?: StatusHistoryItem[];
  analysis?: ComplaintAnalysis | any;
  feedback?: ComplaintFeedback | null;
}

export interface CitizenUser {
  id: number;
  username: string;
  full_name: string;
  email?: string | null;
  role: string;
  is_active: boolean;
}

export interface CitizenSummary {
  total_complaints: number;
  submitted_complaints: number;
  in_progress_complaints: number;
  resolved_complaints: number;
  critical_complaints: number;
}

export interface WardOption {
  id: string;
  name_en: string;
  name_kn: string;
  area_en?: string;
}

export interface TrackingStep {
  status: ComplaintStatus;
  label_kn: string;
  label_en: string;
  date?: string;
  completed: boolean;
  current: boolean;
}
