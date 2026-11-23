import React, { useState, useEffect } from 'react';
import { useLanguage } from '../i18n/LanguageContext';
import { AdminHeader } from '../components/admin/AdminHeader';
import { KPICards } from '../components/admin/KPICards';
import { DepartmentBarChart } from '../components/admin/DepartmentBarChart';
import { UrgencyDonutChart } from '../components/admin/UrgencyDonutChart';
import { ComplaintsTable } from '../components/admin/ComplaintsTable';
import { ComplaintDetailModal } from '../components/admin/ComplaintDetailModal';
import { DuplicateClustersView } from '../components/admin/DuplicateClustersView';
import { LocationHotspotsView } from '../components/admin/LocationHotspotsView';
import { adminApi } from '../services/adminApi';
import {
  DashboardSummary,
  DepartmentStats,
  UrgencyStats,
  DuplicateStats,
  ComplaintFilterParams,
} from '../types/dashboard';
import { Complaint, ComplaintStatus } from '../types';

export const AdminDashboardPage: React.FC = () => {
  const { language, t } = useLanguage();

  const [activeTab, setActiveTab] = useState<'overview' | 'complaints' | 'clusters' | 'locations'>('overview');
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [departmentStats, setDepartmentStats] = useState<DepartmentStats | null>(null);
  const [urgencyStats, setUrgencyStats] = useState<UrgencyStats | null>(null);
  const [duplicateStats, setDuplicateStats] = useState<DuplicateStats | null>(null);

  const [complaints, setComplaints] = useState<Complaint[]>([]);
  const [filters, setFilters] = useState<ComplaintFilterParams>({});
  const [selectedComplaint, setSelectedComplaint] = useState<Complaint | null>(null);

  // Load dashboard data on mount
  useEffect(() => {
    let isMounted = true;
    async function loadData() {
      try {
        const [sumRes, deptRes, urgRes, dupRes, compRes] = await Promise.all([
          adminApi.getSummary(),
          adminApi.getDepartmentStats(),
          adminApi.getUrgencyStats(),
          adminApi.getDuplicateStats(),
          adminApi.getComplaints({}),
        ]);
        if (!isMounted) return;
        setSummary(sumRes);
        setDepartmentStats(deptRes);
        setUrgencyStats(urgRes);
        setDuplicateStats(dupRes);
        const compList = Array.isArray(compRes) ? compRes : ((compRes as any)?.items || []);
        setComplaints(compList);
      } catch (err) {
        console.warn('Dashboard data fetch error:', err);
      }
    }
    loadData();
    return () => {
      isMounted = false;
    };
  }, []);

  // Reload complaints when filters change
  const handleFilterChange = async (newFilters: ComplaintFilterParams) => {
    setFilters(newFilters);
    const updated = await adminApi.getComplaints(newFilters);
    const list = Array.isArray(updated) ? updated : ((updated as any)?.items || []);
    setComplaints(list);
  };

  const handleQuickStatusUpdate = async (id: string, newStatus: ComplaintStatus) => {
    await adminApi.updateComplaintStatus(id, newStatus);
    setComplaints((prev) =>
      prev.map((c) => (c.id === id ? { ...c, status: newStatus } : c))
    );
    if (summary) {
      setSummary({
        ...summary,
        resolved_complaints:
          newStatus === 'resolved'
            ? summary.resolved_complaints + 1
            : summary.resolved_complaints,
      });
    }
  };

  const handleModalSaveStatus = async (
    id: string,
    newStatus: ComplaintStatus,
    notes: string
  ) => {
    await adminApi.updateComplaintStatus(id, newStatus, notes);
    setComplaints((prev) =>
      prev.map((c) => (c.id === id ? { ...c, status: newStatus } : c))
    );
    if (selectedComplaint && selectedComplaint.id === id) {
      setSelectedComplaint({ ...selectedComplaint, status: newStatus });
    }
  };

  return (
    <div className="admin-page-layout" data-testid="admin-dashboard-page">
      <AdminHeader />

      <main className="container admin-main-content">
        {/* Navigation Tabs */}
        <div className="admin-tabs-bar" role="tablist">
          <button
            type="button"
            className={`admin-tab-btn ${activeTab === 'overview' ? 'active' : ''}`}
            onClick={() => setActiveTab('overview')}
            data-testid="tab-overview"
          >
            📊 {t('admin_tab_overview')}
          </button>
          <button
            type="button"
            className={`admin-tab-btn ${activeTab === 'complaints' ? 'active' : ''}`}
            onClick={() => setActiveTab('complaints')}
            data-testid="tab-complaints"
          >
            📋 {t('admin_tab_complaints')} ({complaints.length})
          </button>
          <button
            type="button"
            className={`admin-tab-btn ${activeTab === 'clusters' ? 'active' : ''}`}
            onClick={() => setActiveTab('clusters')}
            data-testid="tab-clusters"
          >
            🔗 {t('admin_tab_clusters')} ({duplicateStats?.total_clusters || 6})
          </button>
          <button
            type="button"
            className={`admin-tab-btn ${activeTab === 'locations' ? 'active' : ''}`}
            onClick={() => setActiveTab('locations')}
            data-testid="tab-locations"
          >
            📍 {t('admin_tab_locations')}
          </button>
        </div>

        {/* Tab 1: Overview & Analytics */}
        {activeTab === 'overview' && (
          <div className="tab-pane-overview">
            <KPICards summary={summary} />

            <div className="charts-grid-layout">
              <DepartmentBarChart stats={departmentStats} />
              <UrgencyDonutChart stats={urgencyStats} />
            </div>

            <div className="dashboard-quick-preview-section">
              <div className="section-header-flex">
                <h3 className="section-title">
                  {language === 'kn' ? 'ಇತ್ತೀಚಿನ ತುರ್ತು ದೂರುಗಳು' : 'Recent Escalated Grievances'}
                </h3>
                <button
                  type="button"
                  className="btn btn-sm btn-outline"
                  onClick={() => setActiveTab('complaints')}
                >
                  {language === 'kn' ? 'ಎಲ್ಲವನ್ನೂ ವೀಕ್ಷಿಸಿ →' : 'View All →'}
                </button>
              </div>
              <ComplaintsTable
                complaints={complaints.slice(0, 3)}
                filters={filters}
                onFilterChange={handleFilterChange}
                onSelectComplaint={setSelectedComplaint}
                onQuickStatusUpdate={handleQuickStatusUpdate}
              />
            </div>
          </div>
        )}

        {/* Tab 2: Grievance Management Table */}
        {activeTab === 'complaints' && (
          <div className="tab-pane-complaints">
            <ComplaintsTable
              complaints={complaints}
              filters={filters}
              onFilterChange={handleFilterChange}
              onSelectComplaint={setSelectedComplaint}
              onQuickStatusUpdate={handleQuickStatusUpdate}
            />
          </div>
        )}

        {/* Tab 3: Recurring Issue Clusters */}
        {activeTab === 'clusters' && (
          <div className="tab-pane-clusters">
            <DuplicateClustersView stats={duplicateStats} />
          </div>
        )}

        {/* Tab 4: Ward Hotspots & Spatial Analytics */}
        {activeTab === 'locations' && (
          <div className="tab-pane-locations">
            <LocationHotspotsView />
          </div>
        )}
      </main>

      {/* Deep-Dive Inspection Modal */}
      {selectedComplaint && (
        <ComplaintDetailModal
          complaint={selectedComplaint}
          onClose={() => setSelectedComplaint(null)}
          onSaveStatus={handleModalSaveStatus}
        />
      )}
    </div>
  );
};
