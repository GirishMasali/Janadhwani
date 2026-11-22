import React from 'react';
import { ComplaintAnalysis } from '../types';
import { useLanguage } from '../i18n/LanguageContext';
import { UrgencyBadge } from './UrgencyBadge';

interface AIPreviewCardProps {
  analysis: ComplaintAnalysis | null;
  isLoading?: boolean;
}

export const AIPreviewCard: React.FC<AIPreviewCardProps> = ({ analysis, isLoading = false }) => {
  const { language, t } = useLanguage();

  if (isLoading) {
    return (
      <div className="ai-preview-card loading" data-testid="ai-preview-loading">
        <div className="ai-preview-spinner"></div>
        <p>{t('ai_detecting')}</p>
      </div>
    );
  }

  if (!analysis) {
    return null;
  }

  // Format department display
  const deptKey = `dept_${analysis.predicted_department}`;
  const deptLabel = t(deptKey) || analysis.predicted_department;

  return (
    <div className="ai-preview-card" data-testid="ai-preview-card">
      <div className="ai-preview-header">
        <span className="ai-badge">🤖 {t('ai_preview_title')}</span>
        <span className="ai-model-tag">{analysis.model_name || 'Janadhwani AI'}</span>
      </div>

      <div className="ai-preview-grid">
        <div className="ai-metric">
          <span className="metric-label">{t('ai_department')}:</span>
          <span className="metric-value department-name">{deptLabel}</span>
        </div>

        <div className="ai-metric">
          <span className="metric-label">{t('ai_category')}:</span>
          <span className="metric-value category-name">
            {analysis.predicted_category.replace(/_/g, ' ')}
          </span>
        </div>

        <div className="ai-metric">
          <span className="metric-label">{t('ai_urgency')}:</span>
          <div className="metric-value">
            <UrgencyBadge urgency={analysis.urgency} />
          </div>
        </div>
      </div>

      {analysis.duplicate_info?.is_duplicate && analysis.duplicate_info.cluster_id && (
        <div className="duplicate-alert" data-testid="duplicate-cluster-alert">
          ⚠️ {t('ai_duplicate_alert', { cluster_id: analysis.duplicate_info.cluster_id })}
        </div>
      )}

      {analysis.summary_kn && language === 'kn' && (
        <div className="ai-summary-box">
          <div className="summary-title">{t('summary_kn_title')}:</div>
          <p className="summary-text">{analysis.summary_kn}</p>
        </div>
      )}

      {analysis.summary_en && language === 'en' && (
        <div className="ai-summary-box">
          <div className="summary-title">{t('summary_en_title')}:</div>
          <p className="summary-text">{analysis.summary_en}</p>
        </div>
      )}
    </div>
  );
};
