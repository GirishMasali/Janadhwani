import React, { useState } from 'react';
import { Complaint, ComplaintStatus } from '../../types';
import { ComplaintFilterParams } from '../../types/dashboard';
import { useLanguage } from '../../i18n/LanguageContext';
import { UrgencyBadge } from '../UrgencyBadge';
import { formatDateTime, getDepartmentDisplayName } from '../../utils/formatters';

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

          {/* Calendar Date Filter */}
          <div className="filter-date-wrapper" style={{ display: 'inline-flex', alignItems: 'center', position: 'relative' }}>
            <input
              type="date"
              className="filter-select filter-date-picker"
              value={filters.date || ''}
              onChange={(e) => onFilterChange({ ...filters, date: e.target.value || undefined })}
              data-testid="filter-date-input"
              aria-label={language === 'kn' ? 'ದಿನಾಂಕದ ಮೂಲಕ ಫಿಲ್ಟರ್ ಮಾಡಿ' : 'Filter by registration date'}
              title={language === 'kn' ? 'ದಿನಾಂಕದ ಮೂಲಕ ದೂರುಗಳನ್ನು ಫಿಲ್ಟರ್ ಮಾಡಿ' : 'Filter complaints registered on this date'}
              style={{
                cursor: 'pointer',
                minWidth: '150px',
                paddingRight: filters.date ? '28px' : '10px',
              }}
            />
            {filters.date && (
              <button
                type="button"
                className="btn-clear-date"
                onClick={() => onFilterChange({ ...filters, date: undefined })}
                data-testid="clear-date-filter-btn"
                title={language === 'kn' ? 'ದಿನಾಂಕ ತೆರವುಗೊಳಿಸಿ' : 'Clear date filter'}
                style={{
                  position: 'absolute',
                  right: '8px',
                  background: 'none',
                  border: 'none',
                  color: '#64748b',
                  fontSize: '13px',
                  cursor: 'pointer',
                  fontWeight: 'bold',
                  padding: '2px',
                }}
              >
                ✕
              </button>
            )}
          </div>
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
                <td colSpan={7} className="table-empty-row" data-testid="table-empty-row" style={{ padding: '2.5rem 1rem', textAlign: 'center' }}>
                  <div style={{ color: '#64748b', fontSize: '0.95rem' }}>
                    <div style={{ fontSize: '1.8rem', marginBottom: '8px' }}>🔍</div>
                    <p style={{ margin: '0 0 10px', fontWeight: 600, color: '#334155' }}>
                      {filters.date
                        ? (language === 'kn'
                            ? `ಆಯ್ಕೆಮಾಡಿದ ದಿನಾಂಕ (${filters.date}) ದಲ್ಲಿ ಯಾವುದೇ ದೂರುಗಳು ದಾಖಲಾಗಿಲ್ಲ.`
                            : `No complaints registered on date: ${filters.date}.`)
                        : (language === 'kn'
                            ? 'ಯಾವುದೇ ದೂರುಗಳು ಲಭ್ಯವಿಲ್ಲ / ಫಿಲ್ಟರ್ ಹೊಂದಿಕೆಯಾಗುತ್ತಿಲ್ಲ.'
                            : 'No complaints match the specified filters.')}
                    </p>
                    {(filters.department || filters.urgency || filters.status || filters.date || filters.search) && (
                      <button
                        type="button"
                        className="btn btn-sm btn-outline"
                        onClick={() => onFilterChange({})}
                        style={{ padding: '6px 14px', fontSize: '0.85rem' }}
                      >
                        {language === 'kn' ? 'ಎಲ್ಲಾ ಫಿಲ್ಟರ್‌ಗಳನ್ನು ತೆರವುಗೊಳಿಸಿ' : 'Clear All Filters'}
                      </button>
                    )}
                  </div>
                </td>
              </tr>
            ) : (
              complaints.map((c) => {
                const deptName = getDepartmentDisplayName(c, language);

                return (
                  <tr
                    key={c.id}
                    className={`table-row ${c.urgency === 'critical' ? 'row-critical' : ''}`}
                    data-testid={`complaint-row-${c.id}`}
                  >
                    <td className="cell-id">
                      <span className="code-badge">{c.tracking_id || (c.id ? `JD-2026-${String(c.id).slice(0, 8).toUpperCase()}` : 'JD-2026-REPORT')}</span>
                      {c.created_at && (
                        <span className="cell-date-sub" style={{ fontSize: '11px', color: '#64748b', display: 'block', marginTop: '2px', fontWeight: 500 }}>
                          {formatDateTime(c.created_at, language)}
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
