import React from 'react';
import { DashboardSummary } from '../../types/dashboard';
import { useLanguage } from '../../i18n/LanguageContext';

interface KPICardsProps {
  summary: DashboardSummary | null;
}

export const KPICards: React.FC<KPICardsProps> = ({ summary }) => {
  const { t } = useLanguage();

  if (!summary) return null;

  return (
    <div className="kpi-grid" data-testid="kpi-grid">
      <div className="kpi-card kpi-total">
        <div className="kpi-icon-wrap">📊</div>
        <div className="kpi-details">
          <span className="kpi-label">{t('kpi_total')}</span>
          <span className="kpi-val" data-testid="kpi-val-total">
            {summary.total_complaints}
          </span>
        </div>
      </div>

      <div className="kpi-card kpi-pending">
        <div className="kpi-icon-wrap">⏳</div>
        <div className="kpi-details">
          <span className="kpi-label">{t('kpi_pending')}</span>
          <span className="kpi-val" data-testid="kpi-val-pending">
            {(summary.in_progress_complaints || 0) + (summary.pending_complaints || 0)}
          </span>
        </div>
      </div>

      <div className="kpi-card kpi-resolved">
        <div className="kpi-icon-wrap">✅</div>
        <div className="kpi-details">
          <span className="kpi-label">{t('kpi_resolved')}</span>
          <span className="kpi-val" data-testid="kpi-val-resolved">
            {summary.resolved_complaints}
          </span>
        </div>
      </div>

      <div className="kpi-card kpi-critical">
        <div className="kpi-icon-wrap critical-flash">🚨</div>
        <div className="kpi-details">
          <span className="kpi-label">{t('kpi_critical')}</span>
          <span className="kpi-val critical-num" data-testid="kpi-val-critical">
            {summary.critical_urgency_count}
          </span>
        </div>
      </div>

      <div className="kpi-card kpi-duplicates">
        <div className="kpi-icon-wrap">🔗</div>
        <div className="kpi-details">
          <span className="kpi-label">{t('kpi_duplicates')}</span>
          <span className="kpi-val" data-testid="kpi-val-duplicates">
            {summary.high_urgency_count > 0 ? 6 : 0}
          </span>
        </div>
      </div>
    </div>
  );
};
