import React, { useState } from 'react';
import { Search, Eye, X, ChevronLeft, ChevronRight } from 'lucide-react';
import { Complaint, ComplaintStatus } from '../../types';
import { ComplaintFilterParams } from '../../types/dashboard';
import { useLanguage } from '../../i18n/LanguageContext';
import { UrgencyBadge } from '../UrgencyBadge';
import { EmptyState } from '../ui/EmptyState';
import { formatDateTime, getDepartmentDisplayName } from '../../utils/formatters';

interface ComplaintsTableProps {
  complaints: Complaint[];
  filters: ComplaintFilterParams;
  onFilterChange: (newFilters: ComplaintFilterParams) => void;
  onSelectComplaint: (complaint: Complaint) => void;
  onQuickStatusUpdate: (id: string, newStatus: ComplaintStatus) => void;
  showPagination?: boolean;
}

export const ComplaintsTable: React.FC<ComplaintsTableProps> = ({
  complaints,
  filters,
  onFilterChange,
  onSelectComplaint,
  onQuickStatusUpdate,
  showPagination = true,
}) => {
  const { language, t } = useLanguage();
  const [updatingId, setUpdatingId] = useState<string | null>(null);
  const [page, setPage] = useState(1);
  const pageSize = 10;

  const handleStatusChange = async (id: string, newStatus: ComplaintStatus) => {
    setUpdatingId(id);
    await onQuickStatusUpdate(id, newStatus);
    setUpdatingId(null);
  };

  // Derive unique wards present in loaded complaints for the Ward filter
  const uniqueWards = Array.from(
    new Set(complaints.map((c) => c.ward).filter((w): w is string => Boolean(w)))
  ).sort();

  // Client-side sorting & pagination over filtered results
  const sortBy = filters.sort_by || 'created_at';
  const sortOrder = filters.sort_order || 'desc';

  const sorted = [...complaints].sort((a, b) => {
    const dir = sortOrder === 'asc' ? 1 : -1;
    if (sortBy === 'urgency') {
      const rank: Record<string, number> = { low: 1, medium: 2, high: 3, critical: 4 };
      return ((rank[a.urgency] || 0) - (rank[b.urgency] || 0)) * dir;
    }
    if (sortBy === 'status') {
      return (a.status || '').localeCompare(b.status || '') * dir;
    }
    if (sortBy === 'ward') {
      return (a.ward || '').localeCompare(b.ward || '') * dir;
    }
    return (new Date(a.created_at).getTime() - new Date(b.created_at).getTime()) * dir;
  });

  const totalPages = Math.max(1, Math.ceil(sorted.length / pageSize));
  const safePage = Math.min(page, totalPages);
  const displayed = showPagination
    ? sorted.slice((safePage - 1) * pageSize, safePage * pageSize)
    : sorted;

  const hasActiveFilters = Boolean(
    filters.department || filters.urgency || filters.status || filters.ward || filters.date || filters.search
  );

  return (
    <div className="admin-table-container" data-testid="complaints-table-container">
      {/* Filter Controls Bar */}
      <div className="table-filters-bar">
        <div className="filter-search-box">
          <Search size={16} className="search-icon-svg" aria-hidden="true" />
          <input
            type="text"
            className="filter-search-input"
            value={filters.search || ''}
            onChange={(e) => {
              setPage(1);
              onFilterChange({ ...filters, search: e.target.value });
            }}
            placeholder={t('placeholder_search_complaints')}
            data-testid="complaints-search-input"
          />
        </div>

        <div className="filter-selects-row">
          <select
            className="filter-select"
            value={filters.department || ''}
            onChange={(e) => {
              setPage(1);
              onFilterChange({ ...filters, department: e.target.value || undefined });
            }}
            data-testid="filter-department-select"
            aria-label="Filter by department"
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
            onChange={(e) => {
              setPage(1);
              onFilterChange({ ...filters, urgency: e.target.value || undefined });
            }}
            data-testid="filter-urgency-select"
            aria-label="Filter by urgency"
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
            onChange={(e) => {
              setPage(1);
              onFilterChange({ ...filters, status: e.target.value || undefined });
            }}
            data-testid="filter-status-select"
            aria-label="Filter by status"
          >
            <option value="">{t('filter_all_statuses')}</option>
            <option value="registered">{t('status_registered')}</option>
            <option value="acknowledged">{t('status_acknowledged')}</option>
            <option value="in_progress">{t('status_in_progress')}</option>
            <option value="escalated">{t('status_escalated')}</option>
            <option value="resolved">{t('status_resolved')}</option>
            <option value="closed">{t('status_closed')}</option>
            <option value="rejected">{t('status_rejected')}</option>
          </select>

          <select
            className="filter-select"
            value={filters.ward || ''}
            onChange={(e) => {
              setPage(1);
              onFilterChange({ ...filters, ward: e.target.value || undefined });
            }}
            data-testid="filter-ward-select"
            aria-label="Filter by ward"
          >
            <option value="">{t('filter_all_wards')}</option>
            {uniqueWards.map((w) => (
              <option key={w} value={w}>
                {w}
              </option>
            ))}
          </select>

          <div className="filter-date-wrapper">
            <input
              type="date"
              className="filter-select filter-date-picker"
              value={filters.date || ''}
              onChange={(e) => {
                setPage(1);
                onFilterChange({ ...filters, date: e.target.value || undefined });
              }}
              data-testid="filter-date-input"
              aria-label={language === 'kn' ? 'ದಿನಾಂಕದ ಮೂಲಕ ಫಿಲ್ಟರ್ ಮಾಡಿ' : 'Filter by registration date'}
            />
            {filters.date && (
              <button
                type="button"
                className="btn-clear-date"
                onClick={() => onFilterChange({ ...filters, date: undefined })}
                data-testid="clear-date-filter-btn"
                aria-label="Clear date filter"
              >
                <X size={14} aria-hidden="true" />
              </button>
            )}
          </div>

          <select
            className="filter-select"
            value={`${sortBy}:${sortOrder}`}
            onChange={(e) => {
              const [sb, so] = e.target.value.split(':') as [
                'created_at' | 'urgency' | 'status' | 'ward',
                'asc' | 'desc'
              ];
              onFilterChange({ ...filters, sort_by: sb, sort_order: so });
            }}
            data-testid="sort-select"
            aria-label="Sort complaints"
          >
            <option value="created_at:desc">{language === 'kn' ? 'ಹೊಸದು ಮೊದಲು' : 'Newest First'}</option>
            <option value="created_at:asc">{language === 'kn' ? 'ಹಳೆಯದು ಮೊದಲು' : 'Oldest First'}</option>
            <option value="urgency:desc">{language === 'kn' ? 'ತುರ್ತು ಮಟ್ಟ (ಹೆಚ್ಚು)' : 'Urgency (Highest)'}</option>
            <option value="status:asc">{language === 'kn' ? 'ಸ್ಥಿತಿ' : 'Status'}</option>
            <option value="ward:asc">{language === 'kn' ? 'ವಾರ್ಡ್' : 'Ward'}</option>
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
              <th>{t('ai_category')}</th>
              <th>{t('th_urgency')}</th>
              <th>{t('th_status')}</th>
              <th>{t('th_ward')}</th>
              <th>{t('th_actions')}</th>
            </tr>
          </thead>
          <tbody>
            {displayed.length === 0 ? (
              <tr>
                <td colSpan={8} className="table-empty-row" data-testid="table-empty-row">
                  <EmptyState
                    title={
                      filters.date
                        ? language === 'kn'
                          ? `ಆಯ್ಕೆಮಾಡಿದ ದಿನಾಂಕ (${filters.date}) ದಲ್ಲಿ ಯಾವುದೇ ದೂರುಗಳು ದಾಖಲಾಗಿಲ್ಲ.`
                          : `No complaints registered on ${filters.date}.`
                        : language === 'kn'
                        ? 'ಯಾವುದೇ ದೂರುಗಳು ಲಭ್ಯವಿಲ್ಲ / ಫಿಲ್ಟರ್ ಹೊಂದಿಕೆಯಾಗುತ್ತಿಲ್ಲ.'
                        : 'No complaints match the current filters.'
                    }
                    action={
                      hasActiveFilters ? (
                        <button
                          type="button"
                          className="btn btn-sm btn-outline"
                          onClick={() => onFilterChange({})}
                        >
                          {language === 'kn' ? 'ಎಲ್ಲಾ ಫಿಲ್ಟರ್‌ಗಳನ್ನು ತೆರವುಗೊಳಿಸಿ' : 'Clear All Filters'}
                        </button>
                      ) : undefined
                    }
                  />
                </td>
              </tr>
            ) : (
              displayed.map((c) => {
                const deptName = getDepartmentDisplayName(c, language);
                const categoryLabel = String(
                  c.category_name_en || c.category_code || c.category_id || 'General'
                ).replace(/_/g, ' ');

                return (
                  <tr
                    key={c.id}
                    className={`table-row ${c.urgency === 'critical' ? 'row-critical' : ''}`}
                    data-testid={`complaint-row-${c.id}`}
                  >
                    <td className="cell-id">
                      <span className="code-badge">
                        {c.tracking_id || `JD-2026-${String(c.id).slice(0, 8).toUpperCase()}`}
                      </span>
                      {c.created_at && (
                        <span className="cell-date-sub">{formatDateTime(c.created_at, language)}</span>
                      )}
                      {c.analysis?.duplicate_info?.is_duplicate && (
                        <span className="duplicate-tag" title="Duplicate cluster member">
                          Clustered
                        </span>
                      )}
                    </td>

                    <td className="cell-text">
                      <p className="table-complaint-preview">
                        {c.summary_en || c.summary_kn || c.complaint_text || 'Civic Grievance'}
                      </p>
                      <span className="table-text-sub">{(c.complaint_text || '').slice(0, 55)}...</span>
                    </td>

                    <td className="cell-dept">{deptName}</td>

                    <td className="cell-category">{categoryLabel}</td>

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
                        aria-label={`Change status for ${c.tracking_id}`}
                      >
                        <option value="registered">{t('status_registered')}</option>
                        <option value="acknowledged">{t('status_acknowledged')}</option>
                        <option value="in_progress">{t('status_in_progress')}</option>
                        <option value="escalated">{t('status_escalated')}</option>
                        <option value="resolved">{t('status_resolved')}</option>
                        <option value="closed">{t('status_closed')}</option>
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
                        <Eye size={14} aria-hidden="true" />
                        <span>{t('btn_inspect')}</span>
                      </button>
                    </td>
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </div>

      {/* Pagination Bar */}
      {showPagination && sorted.length > pageSize && (
        <div className="table-pagination-bar" data-testid="table-pagination-bar">
          <span className="pagination-info">
            {language === 'kn'
              ? `ಪುಟ ${safePage} / ${totalPages} (ಒಟ್ಟು ${sorted.length})`
              : `Page ${safePage} of ${totalPages} (${sorted.length} records)`}
          </span>
          <div className="pagination-controls">
            <button
              type="button"
              className="btn btn-outline btn-sm"
              disabled={safePage <= 1}
              onClick={() => setPage((p) => Math.max(1, p - 1))}
            >
              <ChevronLeft size={15} aria-hidden="true" />
              <span>{language === 'kn' ? 'ಹಿಂದಿನ' : 'Prev'}</span>
            </button>
            <button
              type="button"
              className="btn btn-outline btn-sm"
              disabled={safePage >= totalPages}
              onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
            >
              <span>{language === 'kn' ? 'ಮುಂದಿನ' : 'Next'}</span>
              <ChevronRight size={15} aria-hidden="true" />
            </button>
          </div>
        </div>
      )}
    </div>
  );
};
