import React, { useState } from 'react';
import { BarChart3, Download } from 'lucide-react';
import { DashboardSummary, DepartmentStats } from '../../types/dashboard';
import { useLanguage } from '../../i18n/LanguageContext';
import { adminApi } from '../../services/adminApi';
import { useNotification } from '../ui/NotificationContext';
import { EmptyState } from '../ui/EmptyState';

interface ReportsAnalyticsViewProps {
  summary: DashboardSummary | null;
  departmentStats: DepartmentStats | null;
}

export const ReportsAnalyticsView: React.FC<ReportsAnalyticsViewProps> = ({
  summary,
  departmentStats,
}) => {
  const { language } = useLanguage();
  const { notify } = useNotification();
  const [isExporting, setIsExporting] = useState(false);

  const handleExport = async () => {
    setIsExporting(true);
    try {
      await adminApi.exportReportCsv();
      notify({
        type: 'success',
        message:
          language === 'kn'
            ? 'ವರದಿಯನ್ನು CSV ರೂಪದಲ್ಲಿ ಡೌನ್‌ಲೋಡ್ ಮಾಡಲಾಗಿದೆ.'
            : 'Grievance report exported as CSV.',
      });
    } catch (err: any) {
      notify({
        type: 'error',
        message:
          err?.message ||
          (language === 'kn' ? 'ವರದಿ ರಫ್ತು ವಿಫಲವಾಗಿದೆ.' : 'Officer authentication required to export CSV.'),
      });
    } finally {
      setIsExporting(false);
    }
  };

  const total = summary?.total_complaints || 0;
  const resolved = summary?.resolved_complaints || 0;
  const resolutionRate = total > 0 ? Math.round((resolved / total) * 100) : 0;
  const deptItems = departmentStats?.items || [];

  return (
    <div className="reports-view" data-testid="reports-analytics-view">
      <div className="clusters-header-banner">
        <div>
          <h3 className="clusters-heading">
            <BarChart3 size={18} aria-hidden="true" />
            <span>{language === 'kn' ? 'ವರದಿಗಳು ಮತ್ತು ಇಲಾಖಾ ಕಾರ್ಯಕ್ಷಮತೆ' : 'Reports & Department Performance'}</span>
          </h3>
          <p className="clusters-subtext">
            {language === 'kn'
              ? 'ನೈಜ ದತ್ತಾಂಶ ಆಧಾರಿತ ಇಲಾಖಾವಾರು ಪರಿಹಾರ ದರ ಮತ್ತು ಅಧಿಕೃತ CSV ರಫ್ತು.'
              : 'Database-backed department workload, resolution rate, and official CSV export.'}
          </p>
        </div>
        <button
          type="button"
          className="btn btn-primary btn-sm"
          onClick={handleExport}
          disabled={isExporting}
          data-testid="export-csv-btn"
        >
          <Download size={15} aria-hidden="true" />
          <span>
            {isExporting
              ? '...'
              : language === 'kn'
              ? 'CSV ವರದಿ ರಫ್ತು ಮಾಡಿ'
              : 'Export CSV Report'}
          </span>
        </button>
      </div>

      <div className="citizen-kpi-grid">
        <div className="gov-stat-card">
          <span className="gov-stat-label">{language === 'kn' ? 'ಒಟ್ಟು ದೂರುಗಳು' : 'Total Grievances'}</span>
          <strong className="gov-stat-val">{total}</strong>
        </div>
        <div className="gov-stat-card">
          <span className="gov-stat-label">{language === 'kn' ? 'ಪರಿಹಾರ ದರ' : 'Resolution Rate'}</span>
          <strong className="gov-stat-val text-success">{resolutionRate}%</strong>
        </div>
        <div className="gov-stat-card">
          <span className="gov-stat-label">{language === 'kn' ? 'ಬಾಕಿ ಪ್ರಕರಣಗಳು' : 'Pending / Active'}</span>
          <strong className="gov-stat-val">
            {(summary?.pending_complaints || 0) + (summary?.in_progress_complaints || 0)}
          </strong>
        </div>
        <div className="gov-stat-card">
          <span className="gov-stat-label">{language === 'kn' ? 'ಗಂಭೀರ ತುರ್ತು' : 'Critical Cases'}</span>
          <strong className="gov-stat-val text-danger">{summary?.critical_urgency_count || 0}</strong>
        </div>
      </div>

      {deptItems.length === 0 ? (
        <EmptyState
          title={language === 'kn' ? 'ಇಲಾಖಾ ವರದಿ ಲಭ್ಯವಿಲ್ಲ' : 'No department metrics available'}
        />
      ) : (
        <div className="table-responsive reports-table-wrap">
          <table className="admin-table">
            <thead>
              <tr>
                <th>{language === 'kn' ? 'ಇಲಾಖೆ' : 'Department'}</th>
                <th>{language === 'kn' ? 'ದೂರುಗಳ ಸಂಖ್ಯೆ' : 'Complaint Volume'}</th>
                <th>{language === 'kn' ? 'ಶೇಕಡಾವಾರು ಪಾಲು' : 'Share (%)'}</th>
              </tr>
            </thead>
            <tbody>
              {deptItems.map((d) => (
                <tr key={d.code}>
                  <td>{language === 'kn' ? d.name_kn : d.name_en}</td>
                  <td><strong>{d.count}</strong></td>
                  <td>{d.percentage}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};
