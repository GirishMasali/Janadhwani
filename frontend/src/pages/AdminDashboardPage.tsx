import React, { useState, useEffect } from 'react';
import {
  LayoutDashboard,
  ClipboardList,
  GitMerge,
  MapPin,
  AlertTriangle,
  BarChart3,
} from 'lucide-react';
import { useLanguage } from '../i18n/LanguageContext';
import { AdminHeader } from '../components/admin/AdminHeader';
import { KPICards } from '../components/admin/KPICards';
import { DepartmentBarChart } from '../components/admin/DepartmentBarChart';
import { UrgencyDonutChart } from '../components/admin/UrgencyDonutChart';
import { ComplaintsTable } from '../components/admin/ComplaintsTable';
import { ComplaintDetailModal } from '../components/admin/ComplaintDetailModal';
import { DuplicateClustersView } from '../components/admin/DuplicateClustersView';
import { LocationHotspotsView, WardHotspot } from '../components/admin/LocationHotspotsView';
import { EscalationsView } from '../components/admin/EscalationsView';
import { ReportsAnalyticsView } from '../components/admin/ReportsAnalyticsView';
import { LoadingSkeleton } from '../components/ui/LoadingSkeleton';
import { useNotification } from '../components/ui/NotificationContext';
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

type AdminTab = 'overview' | 'complaints' | 'clusters' | 'locations' | 'escalations' | 'reports';

export const AdminDashboardPage: React.FC = () => {
  const { language, t } = useLanguage();
  const { notify } = useNotification();

  const [activeTab, setActiveTab] = useState<AdminTab>('overview');
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [departmentStats, setDepartmentStats] = useState<DepartmentStats | null>(null);
  const [urgencyStats, setUrgencyStats] = useState<UrgencyStats | null>(null);
  const [duplicateStats, setDuplicateStats] = useState<DuplicateStats | null>(null);
  const [hotspots, setHotspots] = useState<WardHotspot[] | undefined>(undefined);

  const [complaints, setComplaints] = useState<Complaint[]>([]);
  const [filters, setFilters] = useState<ComplaintFilterParams>({});
  const [selectedComplaint, setSelectedComplaint] = useState<Complaint | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let isMounted = true;
    async function loadData() {
      setIsLoading(true);
      try {
        const [sumRes, deptRes, urgRes, dupRes, compRes, hotRes] = await Promise.all([
          adminApi.getSummary(),
          adminApi.getDepartmentStats(),
          adminApi.getUrgencyStats(),
          adminApi.getDuplicateStats(),
          adminApi.getComplaints({}),
          adminApi.getWardHotspots(),
        ]);
        if (!isMounted) return;
        setSummary(sumRes);
        setDepartmentStats(deptRes);
        setUrgencyStats(urgRes);
        setDuplicateStats(dupRes);
        setHotspots(hotRes);
        const compList = Array.isArray(compRes) ? compRes : ((compRes as any)?.items || []);
        compList.sort(
          (a: Complaint, b: Complaint) =>
            new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
        );
        setComplaints(compList);
      } catch (err) {
        console.warn('Dashboard data fetch error:', err);
      } finally {
        if (isMounted) setIsLoading(false);
      }
    }
    loadData();
    return () => {
      isMounted = false;
    };
  }, []);

  const handleFilterChange = async (newFilters: ComplaintFilterParams) => {
    setFilters(newFilters);
    const updated = await adminApi.getComplaints(newFilters);
    const list = Array.isArray(updated) ? updated : ((updated as any)?.items || []);
    list.sort(
      (a: Complaint, b: Complaint) =>
        new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
    );
    setComplaints(list);
  };

  const handleQuickStatusUpdate = async (id: string, newStatus: ComplaintStatus) => {
    await adminApi.updateComplaintStatus(id, newStatus);
    setComplaints((prev) =>
      prev.map((c) => (c.id === id ? { ...c, status: newStatus } : c))
    );
    if (summary && newStatus === 'resolved') {
      setSummary({ ...summary, resolved_complaints: summary.resolved_complaints + 1 });
    }
    notify({
      type: 'success',
      message: t('status_updated_success'),
    });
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
    notify({
      type: 'success',
      message: t('status_updated_success'),
    });
  };

  const handleModalEscalate = async (id: string, reason: string) => {
    try {
      await adminApi.escalateComplaint(id, reason);
    } catch {
      await adminApi.updateComplaintStatus(id, 'escalated', reason);
    }
    setComplaints((prev) =>
      prev.map((c) => (c.id === id ? { ...c, status: 'escalated' } : c))
    );
    notify({
      type: 'warning',
      message:
        language === 'kn'
          ? 'ದೂರನ್ನು ಉನ್ನತ ಅಧಿಕಾರಿಗಳಿಗೆ ಉನ್ನತೀಕರಿಸಲಾಗಿದೆ.'
          : 'Grievance escalated and logged in audit history.',
    });
  };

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
    if (c.status === 'resolved' || c.status === 'closed') acc[dateKey].resolved += 1;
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
        <div className="admin-tabs-bar" role="tablist">
          <button
            type="button"
            className={`admin-tab-btn ${activeTab === 'overview' ? 'active' : ''}`}
            onClick={() => setActiveTab('overview')}
            data-testid="tab-overview"
          >
            <LayoutDashboard size={16} aria-hidden="true" />
            <span>{t('admin_tab_overview')}</span>
          </button>
          <button
            type="button"
            className={`admin-tab-btn ${activeTab === 'complaints' ? 'active' : ''}`}
            onClick={() => setActiveTab('complaints')}
            data-testid="tab-complaints"
          >
            <ClipboardList size={16} aria-hidden="true" />
            <span>{t('admin_tab_complaints')} ({complaints.length})</span>
          </button>
          <button
            type="button"
            className={`admin-tab-btn ${activeTab === 'clusters' ? 'active' : ''}`}
            onClick={() => setActiveTab('clusters')}
            data-testid="tab-clusters"
          >
            <GitMerge size={16} aria-hidden="true" />
            <span>{t('admin_tab_clusters')} ({duplicateStats?.total_clusters ?? 0})</span>
          </button>
          <button
            type="button"
            className={`admin-tab-btn ${activeTab === 'locations' ? 'active' : ''}`}
            onClick={() => setActiveTab('locations')}
            data-testid="tab-locations"
          >
            <MapPin size={16} aria-hidden="true" />
            <span>{t('admin_tab_locations')}</span>
          </button>
          <button
            type="button"
            className={`admin-tab-btn ${activeTab === 'escalations' ? 'active' : ''}`}
            onClick={() => setActiveTab('escalations')}
            data-testid="tab-escalations"
          >
            <AlertTriangle size={16} aria-hidden="true" />
            <span>{language === 'kn' ? 'ಉನ್ನತೀಕರಣಗಳು' : 'Escalations'}</span>
          </button>
          <button
            type="button"
            className={`admin-tab-btn ${activeTab === 'reports' ? 'active' : ''}`}
            onClick={() => setActiveTab('reports')}
            data-testid="tab-reports"
          >
            <BarChart3 size={16} aria-hidden="true" />
            <span>{language === 'kn' ? 'ವರದಿಗಳು' : 'Reports'}</span>
          </button>
        </div>

        {isLoading && activeTab === 'overview' ? (
          <LoadingSkeleton variant="kpi" count={5} />
        ) : null}

        {activeTab === 'overview' && (
          <div className="tab-pane-overview">
            <KPICards summary={summary} todayCount={todayCount} />

            <div className="charts-grid-layout">
              <DepartmentBarChart stats={departmentStats} />
              <UrgencyDonutChart stats={urgencyStats} />
            </div>

            <div className="daily-inflow-card">
              <div className="daily-inflow-header">
                <h3>
                  {language === 'kn'
                    ? 'ದಿನವಾರು ದೂರುಗಳ ಸಂಖ್ಯೆ ಮತ್ತು ವಿವರ'
                    : 'Daily Grievance Inflow & Day-wise Tracking'}
                </h3>
                <span>
                  {language === 'kn'
                    ? 'ದಿನಾಂಕದ ಆಧಾರದ ಮೇಲೆ ದಾಖಲಾದ ದೂರುಗಳ ಪಟ್ಟಿ'
                    : 'Grievances received grouped by registration date'}
                </span>
              </div>
              <div className="table-responsive">
                <table className="admin-table">
                  <thead>
                    <tr>
                      <th>{language === 'kn' ? 'ದಿನಾಂಕ' : 'Date'}</th>
                      <th>{language === 'kn' ? 'ಒಟ್ಟು ದೂರುಗಳು' : 'Total Complaints'}</th>
                      <th>{language === 'kn' ? 'ತುರ್ತು (Critical / High)' : 'Critical / High'}</th>
                      <th>{language === 'kn' ? 'ಪ್ರಸ್ತುತ ಸ್ಥಿತಿ' : 'Status Breakdown'}</th>
                    </tr>
                  </thead>
                  <tbody>
                    {dailyStatsList.length === 0 ? (
                      <tr>
                        <td colSpan={4} className="table-empty-cell">
                          {language === 'kn' ? 'ದಿನಾಂಕವಾರು ಮಾಹಿತಿ ಲಭ್ಯವಿಲ್ಲ' : 'No daily data available yet'}
                        </td>
                      </tr>
                    ) : (
                      dailyStatsList.slice(0, 7).map((d) => {
                        const isToday = new Date(d.date).toDateString() === new Date().toDateString();
                        const dateFormatted = new Date(d.date + 'T00:00:00').toLocaleDateString(
                          language === 'kn' ? 'kn-IN' : 'en-IN',
                          { weekday: 'short', year: 'numeric', month: 'short', day: 'numeric' }
                        );
                        return (
                          <tr
                            key={d.date}
                            className={`daily-row ${isToday ? 'is-today' : ''}`}
                            onClick={() => handleFilterChange({ ...filters, date: d.date })}
                          >
                            <td>
                              <strong>{dateFormatted}</strong>{' '}
                              {isToday && (
                                <span className="today-pill">
                                  {language === 'kn' ? 'ಇಂದು' : 'TODAY'}
                                </span>
                              )}
                            </td>
                            <td>
                              <strong>{d.count}</strong> {language === 'kn' ? 'ದೂರುಗಳು' : 'complaints'}
                            </td>
                            <td>
                              {d.critical > 0 && <span className="crit-chip">{d.critical} Critical</span>}
                              {d.high > 0 && <span className="high-chip">{d.high} High</span>}
                              {d.critical === 0 && d.high === 0 && <span>—</span>}
                            </td>
                            <td>
                              {d.registered} New • {d.in_progress} In Progress • {d.resolved} Resolved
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
                showPagination={false}
              />
            </div>
          </div>
        )}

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

        {activeTab === 'clusters' && (
          <div className="tab-pane-clusters">
            <DuplicateClustersView stats={duplicateStats} />
          </div>
        )}

        {activeTab === 'locations' && (
          <div className="tab-pane-locations">
            <LocationHotspotsView hotspots={hotspots} />
          </div>
        )}

        {activeTab === 'escalations' && (
          <div className="tab-pane-escalations">
            <EscalationsView complaints={complaints} onInspect={setSelectedComplaint} />
          </div>
        )}

        {activeTab === 'reports' && (
          <div className="tab-pane-reports">
            <ReportsAnalyticsView summary={summary} departmentStats={departmentStats} />
          </div>
        )}
      </main>

      {selectedComplaint && (
        <ComplaintDetailModal
          complaint={selectedComplaint}
          onClose={() => setSelectedComplaint(null)}
          onSaveStatus={handleModalSaveStatus}
          onEscalate={handleModalEscalate}
        />
      )}
    </div>
  );
};
