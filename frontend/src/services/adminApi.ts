import {
  DashboardSummary,
  DepartmentStats,
  UrgencyStats,
  DuplicateStats,
  ComplaintFilterParams,
} from '../types/dashboard';
import { Complaint, ComplaintStatus } from '../types';

const API_BASE = '/api';

function getOfficerAuthHeaders(): Record<string, string> {
  const token = sessionStorage.getItem('nodal_officer_token');
  return token ? { Authorization: `Bearer ${token}` } : {};
}

export const adminApi = {
  async getSummary(): Promise<DashboardSummary> {
    try {
      const res = await fetch(`${API_BASE}/dashboard/summary`);
      if (res.ok) return await res.json();
    } catch {
      // ignore
    }
    return {
      total_complaints: 142,
      pending_complaints: 38,
      in_progress_complaints: 52,
      resolved_complaints: 48,
      rejected_complaints: 4,
      high_urgency_count: 24,
      critical_urgency_count: 9,
      data_label: 'Demo/Sample Data.',
    };
  },

  async getDepartmentStats(): Promise<DepartmentStats> {
    try {
      const res = await fetch(`${API_BASE}/dashboard/departments`);
      if (res.ok) return await res.json();
    } catch {
      // ignore
    }
    return {
      total: 142,
      items: [
        { code: 'water_supply', name_en: 'Water Supply (BWSSB)', name_kn: 'ಜಲಮಂಡಳಿ (BWSSB)', count: 42, percentage: 29.58 },
        { code: 'roads', name_en: 'Roads & Infrastructure (BBMP)', name_kn: 'ರಸ್ತೆ ಮತ್ತು ಮೂಲಸೌಕರ್ಯ (BBMP)', count: 34, percentage: 23.94 },
        { code: 'electricity', name_en: 'Electricity (BESCOM)', name_kn: 'ವಿದ್ಯುತ್ ಸರಬರಾಜು (BESCOM)', count: 26, percentage: 18.31 },
        { code: 'sanitation', name_en: 'Sanitation & Waste', name_kn: 'ಘನತ್ಯಾಜ್ಯ ಮತ್ತು ನೈರ್ಮಲ್ಯ', count: 20, percentage: 14.08 },
        { code: 'street_lights', name_en: 'Street Lights', name_kn: 'ಬೀದಿದೀಪಗಳು', count: 12, percentage: 8.45 },
        { code: 'public_transport', name_en: 'Public Transport (BMTC)', name_kn: 'ಸಾರಿಗೆ ನಿಗಮ (BMTC)', count: 8, percentage: 5.63 },
      ],
    };
  },

  async getUrgencyStats(): Promise<UrgencyStats> {
    try {
      const res = await fetch(`${API_BASE}/dashboard/urgency`);
      if (res.ok) return await res.json();
    } catch {
      // ignore
    }
    return {
      total: 142,
      items: [
        { urgency: 'low', count: 45, percentage: 31.69 },
        { urgency: 'medium', count: 64, percentage: 45.07 },
        { urgency: 'high', count: 24, percentage: 16.9 },
        { urgency: 'critical', count: 9, percentage: 6.34 },
      ],
    };
  },

  async getDuplicateStats(): Promise<DuplicateStats> {
    try {
      const res = await fetch(`${API_BASE}/dashboard/duplicates`);
      if (res.ok) return await res.json();
    } catch {
      // ignore
    }
    return {
      total_duplicates_detected: 28,
      total_clusters: 6,
      duplicate_rate_percentage: 19.72,
      clusters: [
        { cluster_id: 'CLUST-water_supply-150-a91f', cluster_name: 'Bellandur Pipeline Burst', area: 'Ward 150 - Bellandur', complaint_count: 8 },
        { cluster_id: 'CLUST-roads-174-c32b', cluster_name: 'HSR 27th Main Pothole Cluster', area: 'Ward 174 - HSR Layout', complaint_count: 6 },
        { cluster_id: 'CLUST-electricity-149-e54a', cluster_name: 'Varthur Transformer Sparking', area: 'Ward 149 - Varthur', complaint_count: 5 },
        { cluster_id: 'CLUST-sanitation-112-f12d', cluster_name: 'Domlur Flyover Garbage Heap', area: 'Ward 112 - Domlur', complaint_count: 4 },
        { cluster_id: 'CLUST-street_lights-85-b88c', cluster_name: 'Doddanekkundi Dark Street', area: 'Ward 85 - Doddanekkundi', complaint_count: 3 },
        { cluster_id: 'CLUST-roads-198-d77e', cluster_name: 'Hemmigepura Drainage Overflow', area: 'Ward 198 - Hemmigepura', complaint_count: 2 },
      ],
    };
  },

  async getTrends(): Promise<{ period: string; points: { date: string; submitted_count: number; resolved_count: number }[] }> {
    try {
      const res = await fetch(`${API_BASE}/dashboard/trends`);
      if (res.ok) return await res.json();
    } catch {
      // ignore
    }
    return {
      period: 'last_30_days',
      points: [],
    };
  },

  async getComplaints(filters: ComplaintFilterParams = {}): Promise<Complaint[]> {
    try {
      const query = new URLSearchParams();
      if (filters.department) query.append('department_id', filters.department);
      if (filters.category) query.append('category_id', filters.category);
      if (filters.urgency) query.append('urgency', filters.urgency);
      if (filters.status) query.append('status', filters.status);
      if (filters.ward) query.append('ward', filters.ward);
      if (filters.search) query.append('search', filters.search);
      if (filters.date) query.append('date', filters.date);
      if (filters.page) query.append('page', String(filters.page));
      if (filters.page_size) query.append('page_size', String(filters.page_size));
      if (filters.sort_by) query.append('sort_by', filters.sort_by);
      if (filters.sort_order) query.append('sort_order', filters.sort_order);

      const queryString = query.toString();
      const url = queryString ? `${API_BASE}/complaints?${queryString}` : `${API_BASE}/complaints`;
      const res = await fetch(url);
      if (res.ok) {
        const data = await res.json();
        const list = Array.isArray(data) ? data : (data?.items || []);
        const formatted: Complaint[] = list.map((item: any) => ({
          ...item,
          tracking_id: item.tracking_id || (item.id ? `JD-2026-${String(item.id).slice(0, 8).toUpperCase()}` : 'JD-2026-REPORT'),
          department_id: item.department_code || (item.department ? item.department.code : '') || item.department_id || 'other',
          category_id: item.category_code || (item.category ? item.category.code : '') || item.category_id || 'general',
          complaint_text: item.complaint_text || '',
          urgency: item.urgency || 'medium',
          status: (item.status === 'submitted' ? 'registered' : item.status) || 'registered',
        }));
        formatted.sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime());
        return formatted;
      }
    } catch (err) {
      console.warn('Backend complaints endpoint unreachable, using fallback:', err);
    }

    // Default mock list for testing & offline admin intelligence
    const sampleComplaints: Complaint[] = [
      {
        id: 'JD-2026-8801',
        tracking_id: 'JD-2026-8801',
        complaint_text: 'ನಮ್ಮ ಬಡಾವಣೆಯಲ್ಲಿ ಕಳೆದ ೪ ದಿನಗಳಿಂದ ಕುಡಿಯುವ ನೀರು ಬರುತ್ತಿಲ್ಲ, ಪೈಪ್ ಲೈನ್ ಲೀಕೇಜ್ ಆಗಿದೆ ದಯವಿಟ್ಟು ಸರಿಪಡಿಸಿ.',
        language: 'kn',
        department_id: 'water_supply',
        category_id: 'pipeline_leakage',
        urgency: 'high',
        status: 'in_progress',
        ward: 'Ward 150 - Bellandur',
        area: 'Near Green Glen Layout',
        summary_kn: 'ಬಡಾವಣೆಯಲ್ಲಿ ೪ ದಿನಗಳಿಂದ ಕುಡಿಯುವ ನೀರು ಇಲ್ಲದೆ ಪೈಪ್ ಲೀಕೇಜ್ ಆಗಿದೆ.',
        summary_en: 'Severe water supply disruption for 4 days due to main pipeline leakage in Bellandur.',
        created_at: new Date(Date.now() - 3600000 * 5).toISOString(),
        updated_at: new Date().toISOString(),
        analysis: {
          predicted_department: 'water_supply',
          predicted_category: 'pipeline_leakage',
          urgency: 'high',
          urgency_confidence: 0.94,
          duplicate_info: { is_duplicate: true, cluster_id: 'CLUST-water_supply-150-a91f', similarity_score: 0.89 },
          summary_kn: 'ಬಡಾವಣೆಯಲ್ಲಿ ೪ ದಿನಗಳಿಂದ ಕುಡಿಯುವ ನೀರು ಇಲ್ಲದೆ ಪೈಪ್ ಲೀಕೇಜ್ ಆಗಿದೆ.',
          summary_en: 'Severe water supply disruption for 4 days due to main pipeline leakage in Bellandur.',
          model_name: 'Janadhwani-IndicBERT-v1',
          inference_latency_ms: 12.4,
        },
      },
      {
        id: 'JD-2026-8802',
        tracking_id: 'JD-2026-8802',
        complaint_text: 'ಟ್ರಾನ್ಸ್‌ಫಾರ್ಮರ್‌ನಲ್ಲಿ ಕಿಡಿ ಹೊತ್ತಿ ಬೆಂಕಿ ಬರುತ್ತಿದೆ, ತಕ್ಷಣ ವಿದ್ಯುತ್ ನಿಲ್ಲಿಸಿ ಸರಿಪಡಿಸಿ ಜೀವಕ್ಕೆ ಅಪಾಯವಿದೆ.',
        language: 'kn',
        department_id: 'electricity',
        category_id: 'transformer_issue',
        urgency: 'critical',
        status: 'registered',
        ward: 'Ward 149 - Varthur',
        area: 'Varthur Main Road',
        summary_kn: 'ಟ್ರಾನ್ಸ್‌ಫಾರ್ಮರ್‌ನಲ್ಲಿ ಕಿಡಿ ಹೊತ್ತಿ ಬೆಂಕಿ ಬರುತ್ತಿದ್ದು ಜೀವಕ್ಕೆ ಅಪಾಯವಿದೆ.',
        summary_en: 'Critical fire hazard from sparking electrical transformer threatening public safety.',
        created_at: new Date(Date.now() - 3600000 * 1).toISOString(),
        updated_at: new Date().toISOString(),
        analysis: {
          predicted_department: 'electricity',
          predicted_category: 'transformer_issue',
          urgency: 'critical',
          urgency_confidence: 0.98,
          duplicate_info: { is_duplicate: false },
          summary_kn: 'ಟ್ರಾನ್ಸ್‌ಫಾರ್ಮರ್‌ನಲ್ಲಿ ಕಿಡಿ ಹೊತ್ತಿ ಬೆಂಕಿ ಬರುತ್ತಿದ್ದು ಜೀವಕ್ಕೆ ಅಪಾಯವಿದೆ.',
          summary_en: 'Critical fire hazard from sparking electrical transformer threatening public safety.',
          model_name: 'Janadhwani-SafetyRules-v1',
          inference_latency_ms: 0.8,
        },
      },
      {
        id: 'JD-2026-8803',
        tracking_id: 'JD-2026-8803',
        complaint_text: 'ಮುಖ್ಯರಸ್ತೆಯಲ್ಲಿ ದೊಡ್ಡ ಗುಂಡಿಗಳು ಬಿದ್ದಿದ್ದು ವಾಹನ ಸವಾರರು ಬಿದ್ದು ಗಾಯಗೊಳ್ಳುತ್ತಿದ್ದಾರೆ.',
        language: 'kn',
        department_id: 'roads',
        category_id: 'pothole',
        urgency: 'medium',
        status: 'registered',
        ward: 'Ward 174 - HSR Layout',
        area: '27th Main, Sector 1',
        summary_kn: 'ಮುಖ್ಯರಸ್ತೆಯ ದೊಡ್ಡ ಗುಂಡಿಗಳಿಂದ ಸವಾರರಿಗೆ ಅಪಾಯ ಉಂಟಾಗಿದೆ.',
        summary_en: 'Deep road potholes causing accident risks on 27th Main arterial stretch.',
        created_at: new Date(Date.now() - 3600000 * 24).toISOString(),
        updated_at: new Date().toISOString(),
        analysis: {
          predicted_department: 'roads',
          predicted_category: 'pothole',
          urgency: 'medium',
          urgency_confidence: 0.91,
          duplicate_info: { is_duplicate: true, cluster_id: 'CLUST-roads-174-c32b', similarity_score: 0.86 },
          summary_kn: 'ಮುಖ್ಯರಸ್ತೆಯ ದೊಡ್ಡ ಗುಂಡಿಗಳಿಂದ ಸವಾರರಿಗೆ ಅಪಾಯ ಉಂಟಾಗಿದೆ.',
          summary_en: 'Deep road potholes causing accident risks on 27th Main arterial stretch.',
          model_name: 'Janadhwani-IndicBERT-v1',
          inference_latency_ms: 11.2,
        },
      },
      {
        id: 'JD-2026-8804',
        tracking_id: 'JD-2026-8804',
        complaint_text: 'ಕಸದ ಲಾರಿ ಹಲವು ದಿನಗಳಿಂದ ಬಂದಿಲ್ಲ, ರಸ್ತೆಯಲ್ಲೇ ಕಸ ಕೊಳೆತು ನಾರುತ್ತಿದೆ.',
        language: 'kn',
        department_id: 'sanitation',
        category_id: 'garbage_accumulation',
        urgency: 'medium',
        status: 'resolved',
        ward: 'Ward 112 - Domlur',
        area: 'Domlur 2nd Stage',
        summary_kn: 'ಕಸದ ವಾಹನ ಬಾರದೆ ರಸ್ತೆಯಲ್ಲಿ ತ್ಯಾಜ್ಯ ಸಂಗ್ರಹವಾಗಿದೆ.',
        summary_en: 'Garbage accumulation due to delayed municipal waste collection trucks in Domlur.',
        created_at: new Date(Date.now() - 3600000 * 72).toISOString(),
        updated_at: new Date().toISOString(),
        analysis: {
          predicted_department: 'sanitation',
          predicted_category: 'garbage_accumulation',
          urgency: 'medium',
          urgency_confidence: 0.92,
          duplicate_info: { is_duplicate: false },
          summary_kn: 'ಕಸದ ವಾಹನ ಬಾರದೆ ರಸ್ತೆಯಲ್ಲಿ ತ್ಯಾಜ್ಯ ಸಂಗ್ರಹವಾಗಿದೆ.',
          summary_en: 'Garbage accumulation due to delayed municipal waste collection trucks in Domlur.',
          model_name: 'Janadhwani-HybridPipeline-v1',
          inference_latency_ms: 1.1,
        },
      },
    ];

    const filtered = sampleComplaints.filter((c) => {
      if (filters.department && c.department_id !== filters.department) return false;
      if (filters.urgency && c.urgency !== filters.urgency) return false;
      if (filters.status && c.status !== filters.status) return false;
      if (filters.ward && c.ward !== filters.ward) return false;
      if (filters.date) {
        if (!c.created_at) return false;
        const localDate = new Date(c.created_at).toLocaleDateString('en-CA');
        const utcDate = c.created_at.slice(0, 10);
        if (localDate !== filters.date && utcDate !== filters.date) return false;
      }
      if (filters.search) {
        const q = filters.search.toLowerCase();
        const textMatch = c.complaint_text.toLowerCase().includes(q);
        const idMatch = c.tracking_id.toLowerCase().includes(q);
        const areaMatch = c.area?.toLowerCase().includes(q) || false;
        const wardMatch = c.ward?.toLowerCase().includes(q) || false;
        const sumEnMatch = c.summary_en?.toLowerCase().includes(q) || false;
        const sumKnMatch = c.summary_kn?.toLowerCase().includes(q) || false;
        if (!textMatch && !idMatch && !areaMatch && !wardMatch && !sumEnMatch && !sumKnMatch) return false;
      }
      return true;
    });
    filtered.sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime());
    return filtered;
  },

  async updateComplaintStatus(
    id: string,
    newStatus: ComplaintStatus,
    comment?: string
  ): Promise<Complaint> {
    try {
      const apiStatus = newStatus === 'registered' ? 'submitted' : newStatus;
      const res = await fetch(`${API_BASE}/complaints/${id}/status`, {
        method: 'PATCH',
        headers: {
          'Content-Type': 'application/json',
          ...getOfficerAuthHeaders(),
        },
        body: JSON.stringify({ status: apiStatus, comment }),
      });
      if (res.ok) {
        return await res.json();
      }
    } catch {
      // ignore
    }

    return {
      id,
      tracking_id: id,
      complaint_text: 'ದೂರು ಪರಿಶೀಲಿಸಲಾಗಿದೆ',
      language: 'kn',
      urgency: 'medium',
      status: newStatus,
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
    };
  },

  async escalateComplaint(id: string, reason: string): Promise<Complaint> {
    const res = await fetch(`${API_BASE}/complaints/${id}/escalate`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        ...getOfficerAuthHeaders(),
      },
      body: JSON.stringify({ status: 'escalated', comment: reason }),
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || `Escalation failed (${res.status})`);
    }
    return await res.json();
  },

  async getWardHotspots(): Promise<any[]> {
    try {
      const res = await fetch(`${API_BASE}/locations/hotspots`);
      if (res.ok) {
        const data = await res.json();
        return Array.isArray(data.hotspots) ? data.hotspots : [];
      }
    } catch {
      // ignore
    }
    return [];
  },

  async getClusterDetails(clusterId: string): Promise<{
    cluster_id: string;
    cluster_name: string;
    area?: string;
    complaint_count: number;
    complaints: Complaint[];
  } | null> {
    try {
      const res = await fetch(`${API_BASE}/dashboard/clusters/${encodeURIComponent(clusterId)}`);
      if (res.ok) return await res.json();
    } catch {
      // ignore
    }
    return null;
  },

  async exportReportCsv(): Promise<void> {
    const res = await fetch(`${API_BASE}/dashboard/export`, {
      headers: { ...getOfficerAuthHeaders() },
    });
    if (!res.ok) {
      throw new Error(`Export failed (${res.status})`);
    }
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'janadhwani_grievances_report.csv';
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  },
};
