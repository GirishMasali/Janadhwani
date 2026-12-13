import React, { useState } from 'react';
import { GitMerge, MapPin, Zap, Eye, X } from 'lucide-react';
import { DuplicateStats } from '../../types/dashboard';
import { Complaint } from '../../types';
import { useLanguage } from '../../i18n/LanguageContext';
import { adminApi } from '../../services/adminApi';
import { EmptyState } from '../ui/EmptyState';
import { ConfirmationDialog } from '../ui/ConfirmationDialog';
import { useNotification } from '../ui/NotificationContext';
import { UrgencyBadge } from '../UrgencyBadge';
import { GrievanceStatusBadge } from '../ui/GrievanceStatusBadge';

interface DuplicateClustersViewProps {
  stats: DuplicateStats | null;
}

export const DuplicateClustersView: React.FC<DuplicateClustersViewProps> = ({ stats }) => {
  const { language, t } = useLanguage();
  const { notify } = useNotification();

  const [inspectingCluster, setInspectingCluster] = useState<{
    cluster_id: string;
    cluster_name: string;
    area?: string;
    complaints: Complaint[];
  } | null>(null);
  const [loadingCluster, setLoadingCluster] = useState(false);
  const [batchClusterId, setBatchClusterId] = useState<string | null>(null);

  if (!stats) return null;

  const clustersList = Array.isArray(stats.clusters) ? stats.clusters : [];

  const handleInspectCluster = async (clusterId: string, clusterName: string, area?: string) => {
    setLoadingCluster(true);
    const details = await adminApi.getClusterDetails(clusterId);
    setLoadingCluster(false);
    if (details) {
      setInspectingCluster(details);
    } else {
      setInspectingCluster({
        cluster_id: clusterId,
        cluster_name: clusterName,
        area,
        complaints: [],
      });
    }
  };

  const handleConfirmBatch = () => {
    if (!batchClusterId) return;
    notify({
      type: 'info',
      title: language === 'kn' ? 'ಬ್ಯಾಚ್ ಕ್ರಮ ದಾಖಲಾಗಿದೆ' : 'Batch Triage Initiated',
      message: `${language === 'kn' ? 'ಕ್ಲಸ್ಟರ್' : 'Cluster'} ${batchClusterId} ${
        language === 'kn' ? 'ಪರಿಶೀಲನೆಗೆ ಗುರುತಿಸಲಾಗಿದೆ.' : 'queued for coordinated ward inspection.'
      }`,
    });
    setBatchClusterId(null);
  };

  return (
    <div className="clusters-view-container" data-testid="duplicate-clusters-view">
      <div className="clusters-header-banner">
        <div>
          <h3 className="clusters-heading">
            <GitMerge size={18} aria-hidden="true" />
            <span>{t('cluster_heading')}</span>
          </h3>
          <p className="clusters-subtext">{t('cluster_desc')}</p>
        </div>
        <div className="clusters-rate-badge">
          <span className="rate-num">{stats.duplicate_rate_percentage || 0}%</span>
          <span className="rate-label">Duplicate Rate</span>
        </div>
      </div>

      {clustersList.length === 0 ? (
        <EmptyState
          title={
            language === 'kn'
              ? 'ಯಾವುದೇ ನಕಲಿ ದೂರುಗಳ ಗುಂಪುಗಳು ಪತ್ತೆಯಾಗಿಲ್ಲ.'
              : 'No recurring duplicate clusters detected yet.'
          }
          description={
            language === 'kn'
              ? 'ಒಂದೇ ಸಮಸ್ಯೆಯ ಹಲವು ದೂರುಗಳು ದಾಖಲಾದಾಗ AI ಸ್ವಯಂಚಾಲಿತವಾಗಿ ಕ್ಲಸ್ಟರ್‌ಗಳನ್ನು ರಚಿಸುತ್ತದೆ.'
              : 'Clusters appear automatically when semantically similar grievances are detected via embeddings.'
          }
        />
      ) : (
        <div className="clusters-grid">
          {clustersList.map((clust) => (
            <div key={clust.cluster_id} className="cluster-card" data-testid={`cluster-card-${clust.cluster_id}`}>
              <div className="cluster-card-top">
                <span className="cluster-id-tag">{clust.cluster_id}</span>
                <span className="cluster-count-badge">{clust.complaint_count} reports</span>
              </div>

              <h4 className="cluster-name">{clust.cluster_name}</h4>
              <p className="cluster-area">
                <MapPin size={14} aria-hidden="true" />
                <span>{clust.area || 'Bengaluru Municipal Ward'}</span>
              </p>

              <div className="cluster-actions">
                <button
                  type="button"
                  className="btn btn-outline btn-sm"
                  onClick={() => handleInspectCluster(clust.cluster_id, clust.cluster_name, clust.area)}
                  disabled={loadingCluster}
                  data-testid={`inspect-cluster-btn-${clust.cluster_id}`}
                >
                  <Eye size={14} aria-hidden="true" />
                  <span>{language === 'kn' ? 'ದೂರುಗಳನ್ನು ವೀಕ್ಷಿಸಿ' : 'Inspect Complaints'}</span>
                </button>
                <button
                  type="button"
                  className="btn btn-primary btn-sm"
                  onClick={() => setBatchClusterId(clust.cluster_id)}
                  data-testid={`batch-action-btn-${clust.cluster_id}`}
                >
                  <Zap size={14} aria-hidden="true" />
                  <span>{t('btn_batch_resolve')}</span>
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Cluster Drill-down Panel */}
      {inspectingCluster && (
        <div className="modal-backdrop" onClick={() => setInspectingCluster(null)}>
          <div className="modal-card" onClick={(e) => e.stopPropagation()} role="dialog" aria-modal="true">
            <div className="modal-header">
              <div>
                <span className="modal-tag">{inspectingCluster.cluster_id}</span>
                <h3 className="modal-title">{inspectingCluster.cluster_name}</h3>
              </div>
              <button
                type="button"
                className="modal-close-btn"
                onClick={() => setInspectingCluster(null)}
                aria-label="Close cluster details"
              >
                <X size={18} />
              </button>
            </div>
            <div className="modal-body">
              {inspectingCluster.complaints.length === 0 ? (
                <EmptyState
                  title={language === 'kn' ? 'ಕ್ಲಸ್ಟರ್ ದೂರುಗಳು ಲಭ್ಯವಿಲ್ಲ' : 'No linked complaints in database'}
                  description={
                    language === 'kn'
                      ? 'ಈ ಕ್ಲಸ್ಟರ್‌ಗೆ ಸಂಬಂಧಿಸಿದ ದೂರುಗಳು ಇನ್ನೂ ಲಭ್ಯವಿಲ್ಲ.'
                      : 'Individual grievance records linked to this cluster ID will appear here.'
                  }
                />
              ) : (
                <div className="citizen-grievances-list">
                  {inspectingCluster.complaints.map((c) => (
                    <div key={c.id} className="citizen-grievance-row">
                      <div className="row-main">
                        <div className="row-meta">
                          <span className="detail-tag">{c.tracking_id}</span>
                          <UrgencyBadge urgency={c.urgency} />
                          <GrievanceStatusBadge status={c.status} />
                        </div>
                        <p className="row-text">{c.complaint_text}</p>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      <ConfirmationDialog
        isOpen={Boolean(batchClusterId)}
        title={language === 'kn' ? 'ಬ್ಯಾಚ್ ಕ್ರಮ ದೃಢೀಕರಣ' : 'Confirm Batch Ward Action'}
        message={
          language === 'kn'
            ? `ಕ್ಲಸ್ಟರ್ ${batchClusterId} ಅಡಿಯಲ್ಲಿರುವ ದೂರುಗಳಿಗೆ ಸಂಯೋಜಿತ ವಾರ್ಡ್ ಪರಿಶೀಲನೆಯನ್ನು ಪ್ರಾರಂಭಿಸುವುದೇ?`
            : `Queue coordinated ward inspection for cluster ${batchClusterId}?`
        }
        onConfirm={handleConfirmBatch}
        onCancel={() => setBatchClusterId(null)}
      />
    </div>
  );
};
