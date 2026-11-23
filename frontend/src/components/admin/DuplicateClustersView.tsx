import React from 'react';
import { DuplicateStats } from '../../types/dashboard';
import { useLanguage } from '../../i18n/LanguageContext';

interface DuplicateClustersViewProps {
  stats: DuplicateStats | null;
}

export const DuplicateClustersView: React.FC<DuplicateClustersViewProps> = ({ stats }) => {
  const { language, t } = useLanguage();

  if (!stats) return null;

  const clustersList = Array.isArray(stats.clusters) ? stats.clusters : [];

  return (
    <div className="clusters-view-container" data-testid="duplicate-clusters-view">
      <div className="clusters-header-banner">
        <div>
          <h3 className="clusters-heading">🔗 {t('cluster_heading')}</h3>
          <p className="clusters-subtext">{t('cluster_desc')}</p>
        </div>
        <div className="clusters-rate-badge">
          <span className="rate-num">{stats.duplicate_rate_percentage || 0}%</span>
          <span className="rate-label">Duplicate Rate</span>
        </div>
      </div>

      <div className="clusters-grid">
        {clustersList.length === 0 ? (
          <div className="p-8 text-center text-slate-500 bg-white rounded-xl border border-slate-200 col-span-full">
            <span className="text-3xl block mb-2">🔍</span>
            <p className="font-medium text-slate-700">
              {language === 'kn' ? 'ಯಾವುದೇ ನಕಲಿ ದೂರುಗಳ ಗುಂಪುಗಳು ಪತ್ತೆಯಾಗಿಲ್ಲ.' : 'No duplicate clusters detected in current grievances.'}
            </p>
            <p className="text-xs text-slate-400 mt-1">
              {language === 'kn' ? 'ಒಂದೇ ಸಮಸ್ಯೆಯ ಹಲವು ದೂರುಗಳು ದಾಖಲಾದಾಗ AI ಸ್ವಯಂಚಾಲಿತವಾಗಿ ಗುಂಪು ಮಾಡುತ್ತದೆ.' : 'Clusters form automatically via SBERT embeddings when recurring grievances are filed.'}
            </p>
          </div>
        ) : (
          clustersList.map((clust) => (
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
        )))}
      </div>
    </div>
  );
};
