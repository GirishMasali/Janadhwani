import { UrgencyLevel } from './index';

export interface DashboardSummary {
  total_complaints: number;
  pending_complaints: number;
  in_progress_complaints: number;
  resolved_complaints: number;
  rejected_complaints: number;
  high_urgency_count: number;
  critical_urgency_count: number;
  data_label: string;
}

export interface DepartmentStatItem {
  department_id?: number;
  code: string;
  name_en: string;
  name_kn: string;
  count: number;
  percentage: number;
}

export interface DepartmentStats {
  items: DepartmentStatItem[];
  total: number;
}

export interface CategoryStatItem {
  category_id?: number;
  code: string;
  name_en: string;
  name_kn: string;
  department_code?: string;
  count: number;
}

export interface CategoryStats {
  items: CategoryStatItem[];
  total: number;
}

export interface UrgencyStatItem {
  urgency: UrgencyLevel;
  count: number;
  percentage: number;
}

export interface UrgencyStats {
  items: UrgencyStatItem[];
  total: number;
}

export interface TrendPoint {
  date: string;
  submitted_count: number;
  resolved_count: number;
}

export interface TrendStats {
  points: TrendPoint[];
  period: string;
}

export interface LocationStatItem {
  area: string;
  ward?: string;
  count: number;
  critical_count: number;
  top_department?: string;
}

export interface LocationStats {
  items: LocationStatItem[];
  total_areas: number;
}

export interface DuplicateClusterSummary {
  cluster_id: string;
  cluster_name: string;
  area?: string;
  complaint_count: number;
}

export interface DuplicateStats {
  total_duplicates_detected: number;
  total_clusters: number;
  duplicate_rate_percentage: number;
  clusters: DuplicateClusterSummary[];
}

export interface ComplaintFilterParams {
  department?: string;
  category?: string;
  urgency?: string;
  status?: string;
  ward?: string;
  search?: string;
  date?: string;
  page?: number;
  page_size?: number;
  sort_by?: 'created_at' | 'urgency' | 'status' | 'ward';
  sort_order?: 'asc' | 'desc';
}
