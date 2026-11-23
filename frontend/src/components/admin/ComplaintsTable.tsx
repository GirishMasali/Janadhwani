import React, { useState } from 'react';
import { Complaint, ComplaintStatus } from '../../types';
import { ComplaintFilterParams } from '../../types/dashboard';
import { useLanguage } from '../../i18n/LanguageContext';
import { UrgencyBadge } from '../UrgencyBadge';

interface ComplaintsTableProps {
  complaints: Complaint[];
  filters: ComplaintFilterParams;
  onFilterChange: (newFilters: ComplaintFilterParams) => void;
  onSelectComplaint: (complaint: Complaint) => void;
  onQuickStatusUpdate: (id: string, newStatus: ComplaintStatus) => void;
}

export const ComplaintsTable: React.FC<ComplaintsTableProps> = ({
  complaints,
  filters,
  onFilterChange,
  onSelectComplaint,
  onQuickStatusUpdate,
}) => {
  const { language, t } = useLanguage();
  const [updatingId, setUpdatingId] = useState<string | null>(null);

  const handleStatusChange = async (id: string, newStatus: ComplaintStatus) => {
    setUpdatingId(id);
    await onQuickStatusUpdate(id, newStatus);
    setUpdatingId(null);
  };

  return (
    <div className="admin-table-container" data-testid="complaints-table-container">
      {/* Filter Controls Bar */}
      <div className="table-filters-bar">
        <div className="filter-search-box">
          <span className="search-icon">🔍</span>
          <input
            type="text"
            className="filter-search-input"
            value={filters.search || ''}
            onChange={(e) => onFilterChange({ ...filters, search: e.target.value })}
            placeholder={t('placeholder_search_complaints')}
            data-testid="complaints-search-input"
          />
        </div>

        <div className="filter-selects-row">
          <select
            className="filter-select"
            value={filters.department || ''}
            onChange={(e) => onFilterChange({ ...filters, department: e.target.value || undefined })}
            data-testid="filter-department-select"
          >
            <option value="">{t('filter_all_departments')}</option>
            <option value="water_supply">{t('dept_water_supply')}</option>
            <option value="electricity">{t('dept_electricity')}</option>
            <option value="roads">{t('dept_roads')}</option>
            <option value="sanitation">{t('dept_sanitation')}</option>
            <option value="street_lights">{t('dept_street_lights')}</option>
            <option value="public_transport">{t('dept_public_transport')}</option>
          </select>

          <select
            className="filter-select"
            value={filters.urgency || ''}
            onChange={(e) => onFilterChange({ ...filters, urgency: e.target.value || undefined })}
            data-testid="filter-urgency-select"
          >
            <option value="">{t('filter_all_urgencies')}</option>
            <option value="low">{t('urgency_low')}</option>
            <option value="medium">{t('urgency_medium')}</option>
            <option value="high">{t('urgency_high')}</option>
            <option value="critical">{t('urgency_critical')}</option>
          </select>

          <select
            className="filter-select"
            value={filters.status || ''}
            onChange={(e) => onFilterChange({ ...filters, status: e.target.value || undefined })}
            data-testid="filter-status-select"
          >
            <option value="">{t('filter_all_statuses')}</option>
            <option value="registered">{t('status_registered')}</option>
            <option value="in_progress">{t('status_in_progress')}</option>
            <option value="resolved">{t('status_resolved')}</option>
            <option value="rejected">{t('status_rejected')}</option>
          </select>
        </div>
      </div>

      {/* Grievance Table */}
      <div className="table-responsive">
        <table className="admin-table" data-testid="complaints-data-table">
          <thead>
            <tr>
              <th>{t('th_tracking_id')}</th>
              <th>{t('th_complaint_text')}</th>
              <th>{t('th_department')}</th>
              <th>{t('th_urgency')}</th>
              <th>{t('th_status')}</th>
              <th>{t('th_ward')}</th>
              <th>{t('th_actions')}</th>
            </tr>
          </thead>
          <tbody>
            {complaints.length === 0 ? (
              <tr>
                <td colSpan={7} className="table-empty-row" data-testid="table-empty-row">
                  {language === 'kn'
                    ? 'ಯಾವುದೇ ದೂರುಗಳು ಲಭ್ಯವಿಲ್ಲ / ಫಿಲ್ಟರ್ ಹೊಂದಿಕೆಯಾಗುತ್ತಿಲ್ಲ.'
                    : 'No complaints match the specified filters.'}
                </td>
              </tr>
            ) : (
              complaints.map((c) => {
                const deptKey = `dept_${c.department_id}` as const;
                const deptName = t(deptKey) || c.department_id || 'General';

                return (
                  <tr
                    key={c.id}
                    className={`table-row ${c.urgency === 'critical' ? 'row-critical' : ''}`}
                    data-testid={`complaint-row-${c.id}`}
                  >
                    <td className="cell-id">
                      <span className="code-badge">{c.tracking_id || c.id}</span>
                      {c.created_at && (
                        <span className="cell-date-sub" style={{ fontSize: '11px', color: '#64748b', display: 'block', marginTop: '2px' }}>
                          {new Date(c.created_at).toLocaleDateString(language === 'kn' ? 'kn-IN' : 'en-IN', {
                            month: 'short',
                            day: 'numeric',
                            hour: '2-digit',
                            minute: '2-digit',
                          })}
                        </span>
                      )}
                      {c.analysis?.duplicate_info?.is_duplicate && (
                        <span className="duplicate-tag" title="Duplicate cluster member">
                          🔗 Clustered
                        </span>
                      )}
                    </td>

                    <td className="cell-text">
                      <p className="table-complaint-preview">
                        {c.summary_en || c.summary_kn || c.complaint_text || 'Civic Grievance'}
                      </p>
                      <span className="table-text-sub">
                        {(c.complaint_text || '').slice(0, 55)}...
                      </span>
                    </td>

                    <td className="cell-dept">{deptName}</td>

                    <td className="cell-urgency">
                      <UrgencyBadge urgency={c.urgency} />
                    </td>

                    <td className="cell-status">
                      <select
                        className={`table-status-select select-status-${c.status}`}
                        value={c.status}
                        onChange={(e) => handleStatusChange(c.id, e.target.value as ComplaintStatus)}
                        disabled={updatingId === c.id}
                        data-testid={`status-select-${c.id}`}
                      >
                        <option value="registered">{t('status_registered')}</option>
                        <option value="in_progress">{t('status_in_progress')}</option>
                        <option value="resolved">{t('status_resolved')}</option>
                        <option value="rejected">{t('status_rejected')}</option>
                      </select>
                    </td>

                    <td className="cell-ward">
                      <span className="ward-pill">{c.ward || 'Bengaluru'}</span>
                    </td>

                    <td className="cell-actions">
                      <button
                        type="button"
                        className="btn-table-inspect"
                        onClick={() => onSelectComplaint(c)}
                        data-testid={`inspect-btn-${c.id}`}
                      >
                        👁️ {t('btn_inspect')}
                      </button>
                    </td>
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};
