import React from 'react';
import { DuplicateStats } from '../../types/dashboard';
import { useLanguage } from '../../i18n/LanguageContext';

interface DuplicateClustersViewProps {
  stats: DuplicateStats | null;
}

export const DuplicateClustersView: React.FC<DuplicateClustersViewProps> = ({ stats }) => {
  const { t } = useLanguage();

  if (!stats) return null;

  return (
    <div className="clusters-view-container" data-testid="duplicate-clusters-view">
      <div className="clusters-header-banner">
        <div>
          <h3 className="clusters-heading">🔗 {t('cluster_heading')}</h3>
          <p className="clusters-subtext">{t('cluster_desc')}</p>
        </div>
        <div className="clusters-rate-badge">
          <span className="rate-num">{stats.duplicate_rate_percentage}%</span>
          <span className="rate-label">Duplicate Rate</span>
        </div>
      </div>

      <div className="clusters-grid">
        {stats.clusters.map((clust) => (
          <div key={clust.cluster_id} className="cluster-card" data-testid={`cluster-card-${clust.cluster_id}`}>
            <div className="cluster-card-top">
              <span className="cluster-id-tag">{clust.cluster_id}</span>
              <span className="cluster-count-badge">
                {clust.complaint_count} reports
              </span>
            </div>

            <h4 className="cluster-name">{clust.cluster_name}</h4>
            <p className="cluster-area">📍 {clust.area || 'Bengaluru Municipal Ward'}</p>

            <div className="cluster-actions">
              <button
                type="button"
                className="btn btn-outline btn-sm"
                onClick={() => alert(`Batch dispatching action for ${clust.cluster_id}`)}
                data-testid={`batch-action-btn-${clust.cluster_id}`}
              >
                ⚡ {t('btn_batch_resolve')}
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
