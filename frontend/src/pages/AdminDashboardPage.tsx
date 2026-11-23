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
import { parseUtcDate } from '../utils/formatters';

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
        compList.sort((a: Complaint, b: Complaint) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime());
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
    list.sort((a: Complaint, b: Complaint) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime());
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

  // Calculate today's grievance inflow count (in local time)
  const todayCount = complaints.filter((c) => {
    if (!c.created_at) return false;
    const d = parseUtcDate(c.created_at);
    const now = new Date();
    return (
      d.getFullYear() === now.getFullYear() &&
      d.getMonth() === now.getMonth() &&
      d.getDate() === now.getDate()
    );
  }).length;

  // Day-wise aggregation for "the particular day have this much complaints"
  const dailyGroups = complaints.reduce((acc, c) => {
    if (!c.created_at) return acc;
    const d = parseUtcDate(c.created_at);
    const dateKey = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
    if (!acc[dateKey]) {
      acc[dateKey] = {
        date: dateKey,
        count: 0,
        critical: 0,
        high: 0,
        resolved: 0,
        in_progress: 0,
        registered: 0,
      };
    }
    acc[dateKey].count += 1;
    if (c.urgency === 'critical') acc[dateKey].critical += 1;
    if (c.urgency === 'high') acc[dateKey].high += 1;
    if (c.status === 'resolved') acc[dateKey].resolved += 1;
    else if (c.status === 'in_progress') acc[dateKey].in_progress += 1;
    else acc[dateKey].registered += 1;
    return acc;
  }, {} as Record<string, { date: string; count: number; critical: number; high: number; resolved: number; in_progress: number; registered: number }>);

  const dailyStatsList = Object.values(dailyGroups).sort(
    (a, b) => new Date(b.date).getTime() - new Date(a.date).getTime()
  );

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
            <KPICards summary={summary} todayCount={todayCount} />

            <div className="charts-grid-layout">
              <DepartmentBarChart stats={departmentStats} />
              <UrgencyDonutChart stats={urgencyStats} />
            </div>

            {/* Daily Inflow Breakdown Section */}
            <div className="daily-inflow-card" style={{ background: '#ffffff', borderRadius: '12px', border: '1px solid #e2e8f0', padding: '1.25rem', marginBottom: '1.75rem', boxShadow: '0 1px 3px rgba(0,0,0,0.05)' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem', flexWrap: 'wrap', gap: '8px' }}>
                <h3 style={{ fontSize: '1.1rem', fontWeight: 600, color: '#1e293b', margin: 0, display: 'flex', alignItems: 'center', gap: '8px' }}>
                  📅 {language === 'kn' ? 'ದಿನವಾರು ದೂರುಗಳ ಸಂಖ್ಯೆ ಮತ್ತು ವಿವರ' : 'Daily Grievance Inflow & Day-wise Tracking'}
                </h3>
                <span style={{ fontSize: '0.85rem', color: '#64748b' }}>
                  {language === 'kn' ? 'ದಿನಾಂಕದ ಆಧಾರದ ಮೇಲೆ ದಾಖಲಾದ ದೂರುಗಳ ಪಟ್ಟಿ' : 'Grievances received grouped by registration date'}
                </span>
              </div>
              <div style={{ overflowX: 'auto' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.9rem' }}>
                  <thead>
                    <tr style={{ background: '#f8fafc', borderBottom: '2px solid #e2e8f0', textAlign: 'left', color: '#475569' }}>
                      <th style={{ padding: '10px 14px' }}>{language === 'kn' ? 'ದಿನಾಂಕ' : 'Date'}</th>
                      <th style={{ padding: '10px 14px' }}>{language === 'kn' ? 'ಒಟ್ಟು ದೂರುಗಳು' : 'Total Complaints'}</th>
                      <th style={{ padding: '10px 14px' }}>{language === 'kn' ? 'ತುರ್ತು (Critical / High)' : 'Critical / High'}</th>
                      <th style={{ padding: '10px 14px' }}>{language === 'kn' ? 'ಪ್ರಸ್ತುತ ಸ್ಥಿತಿ' : 'Status Breakdown'}</th>
                    </tr>
                  </thead>
                  <tbody>
                    {dailyStatsList.length === 0 ? (
                      <tr>
                        <td colSpan={4} style={{ padding: '16px', textAlign: 'center', color: '#94a3b8' }}>
                          {language === 'kn' ? 'ದಿನಾಂಕವಾರು ಮಾಹಿತಿ ಲಭ್ಯವಿಲ್ಲ' : 'No daily data available yet'}
                        </td>
                      </tr>
                    ) : (
                      dailyStatsList.slice(0, 7).map((d) => {
                        const isToday = new Date(d.date).toDateString() === new Date().toDateString();
                        const dateFormatted = new Date(d.date + 'T00:00:00').toLocaleDateString(language === 'kn' ? 'kn-IN' : 'en-IN', {
                          weekday: 'short',
                          year: 'numeric',
                          month: 'short',
                          day: 'numeric',
                        });
                        return (
                          <tr
                            key={d.date}
                            style={{
                              borderBottom: '1px solid #f1f5f9',
                              background: isToday ? '#eff6ff' : 'transparent',
                              cursor: 'pointer',
                            }}
                            onClick={() => handleFilterChange({ ...filters, date: d.date })}
                            title={language === 'kn' ? 'ಈ ದಿನಾಂಕದ ದೂರುಗಳನ್ನು ವೀಕ್ಷಿಸಿ' : 'Click to filter complaints for this date'}
                          >
                            <td style={{ padding: '10px 14px', fontWeight: 600, color: isToday ? '#1d4ed8' : '#334155' }}>
                              {dateFormatted} {isToday && <span style={{ fontSize: '10px', background: '#3b82f6', color: '#fff', padding: '2px 6px', borderRadius: '4px', marginLeft: '6px' }}>{language === 'kn' ? 'ಇಂದು' : 'TODAY'}</span>}
                            </td>
                            <td style={{ padding: '10px 14px', fontWeight: 700, fontSize: '1rem', color: '#0f172a' }}>
                              {d.count} {language === 'kn' ? 'ದೂರುಗಳು' : 'complaints'}
                            </td>
                            <td style={{ padding: '10px 14px' }}>
                              {d.critical > 0 && (
                                <span style={{ background: '#fee2e2', color: '#b91c1c', padding: '3px 8px', borderRadius: '4px', fontWeight: 600, marginRight: '6px', fontSize: '0.8rem' }}>
                                  🚨 {d.critical} Critical
                                </span>
                              )}
                              {d.high > 0 && (
                                <span style={{ background: '#ffedd5', color: '#c2410c', padding: '3px 8px', borderRadius: '4px', fontWeight: 600, fontSize: '0.8rem' }}>
                                  ⚠️ {d.high} High
                                </span>
                              )}
                              {d.critical === 0 && d.high === 0 && (
                                <span style={{ color: '#64748b', fontSize: '0.85rem' }}>-</span>
                              )}
                            </td>
                            <td style={{ padding: '10px 14px', fontSize: '0.85rem', color: '#475569' }}>
                              <span style={{ color: '#2563eb', fontWeight: 500 }}>{d.registered} New</span> •{' '}
                              <span style={{ color: '#d97706', fontWeight: 500 }}>{d.in_progress} In Progress</span> •{' '}
                              <span style={{ color: '#16a34a', fontWeight: 500 }}>{d.resolved} Resolved</span>
                            </td>
                          </tr>
                        );
                      })
                    )}
                  </tbody>
                </table>
              </div>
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
                complaints={complaints.slice(0, 8)}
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
