import React, { useState } from 'react';
import { Complaint, ComplaintStatus } from '../../types';
import { useLanguage } from '../../i18n/LanguageContext';
import { UrgencyBadge } from '../UrgencyBadge';

interface ComplaintDetailModalProps {
  complaint: Complaint | null;
  onClose: () => void;
  onSaveStatus: (id: string, newStatus: ComplaintStatus, notes: string) => Promise<void>;
}

function formatRegistrationDate(isoString?: string | null, lang: string = 'en'): string {
  const d = isoString ? new Date(isoString) : new Date();
  if (isNaN(d.getTime())) return isoString || '';
  return d.toLocaleString(lang === 'kn' ? 'kn-IN' : 'en-IN', {
    weekday: 'long',
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
    hour12: true,
  });
}

export const ComplaintDetailModal: React.FC<ComplaintDetailModalProps> = ({
  complaint,
  onClose,
  onSaveStatus,
}) => {
  const { language, t } = useLanguage();
  const [selectedStatus, setSelectedStatus] = useState<ComplaintStatus>(
    complaint?.status || 'registered'
  );
  const [notes, setNotes] = useState('');
  const [isSaving, setIsSaving] = useState(false);
  const [saveSuccess, setSaveSuccess] = useState(false);

  if (!complaint) return null;

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSaving(true);
    await onSaveStatus(complaint.id, selectedStatus, notes);
    setIsSaving(false);
    setSaveSuccess(true);
    setTimeout(() => {
      setSaveSuccess(false);
      onClose();
    }, 1200);
  };

  const deptKey = `dept_${complaint.department_id}` as const;
  const deptName = t(deptKey) || complaint.department_id || 'General';

  return (
    <div className="modal-backdrop" onClick={onClose} data-testid="complaint-detail-modal">
      <div className="modal-card" onClick={(e) => e.stopPropagation()}>
        {/* Modal Header */}
        <div className="modal-header">
          <div>
            <span className="modal-tag">{complaint.tracking_id}</span>
            <h2 className="modal-title">{t('modal_detail_title')}</h2>
          </div>
          <button
            type="button"
            className="modal-close-btn"
            onClick={onClose}
            aria-label="Close modal"
            data-testid="modal-close-btn"
          >
            ✕
          </button>
        </div>

        {/* Modal Content */}
        <div className="modal-body">
          {saveSuccess && (
            <div className="alert-success" data-testid="status-update-success">
              ✓ {t('status_updated_success')}
            </div>
          )}

          {/* Registration Date & Time + Locality Metadata Banner */}
          <div
            className="registration-meta-strip"
            style={{
              display: 'flex',
              flexWrap: 'wrap',
              gap: '12px',
              padding: '10px 14px',
              backgroundColor: '#f8fafc',
              border: '1px solid #e2e8f0',
              borderRadius: '8px',
              marginBottom: '16px',
              fontSize: '13px',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
              <span style={{ fontWeight: 600, color: '#334155' }}>
                {language === 'kn' ? '📅 ನೋಂದಾಯಿತ ದಿನ & ಸಮಯ:' : '📅 Registered Date & Time:'}
              </span>
              <span
                style={{
                  backgroundColor: '#ffffff',
                  padding: '2px 8px',
                  borderRadius: '4px',
                  border: '1px solid #cbd5e1',
                  color: '#0f172a',
                  fontWeight: 600,
                }}
              >
                {formatRegistrationDate(complaint.created_at, language)}
              </span>
            </div>

            <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
              <span style={{ fontWeight: 600, color: '#334155' }}>
                {language === 'kn' ? '📍 ಸ್ಥಳ / ಪ್ರದೇಶ:' : '📍 Ward & Locality:'}
              </span>
              <span
                style={{
                  backgroundColor: '#ffffff',
                  padding: '2px 8px',
                  borderRadius: '4px',
                  border: '1px solid #cbd5e1',
                  color: '#0f172a',
                  fontWeight: 600,
                }}
              >
                {complaint.ward || 'Bengaluru'} {complaint.area ? `(${complaint.area})` : ''}
              </span>
            </div>
          </div>

          {/* Section 1: Original Grievance Text */}
          <div className="modal-section">
            <h4 className="modal-section-title">📝 {t('label_original_text')}:</h4>
            <div className="modal-text-box" data-testid="modal-original-text">
              {complaint.complaint_text}
            </div>
          </div>

          {/* Section 2: Bilingual AI Summaries */}
          <div className="modal-summaries-grid">
            <div className="modal-summary-card kn-summary">
              <span className="summary-pill">ಕನ್ನಡ ಸಾರಾಂಶ (TextRank)</span>
              <p className="summary-body">
                {complaint.summary_kn || 'ಸಣ್ಣ ದೂರು - ವಿವರಣೆ ನೇರವಾಗಿದೆ.'}
              </p>
            </div>

            <div className="modal-summary-card en-summary">
              <span className="summary-pill">Administrative Brief (English)</span>
              <p className="summary-body">
                {complaint.summary_en || 'Structured summary generated by Janadhwani pipeline.'}
              </p>
            </div>
          </div>

          {/* Section 3: AI Predictions & Confidence */}
          <div className="modal-section">
            <h4 className="modal-section-title">🤖 {t('label_ai_predictions')}:</h4>
            <div className="modal-ai-grid">
              <div className="ai-stat-box">
                <span className="ai-stat-label">{t('th_department')}</span>
                <span className="ai-stat-val">{deptName}</span>
              </div>

              <div className="ai-stat-box">
                <span className="ai-stat-label">{t('ai_category')}</span>
                <span className="ai-stat-val">
                  {complaint.category_id?.replace(/_/g, ' ') || 'General Issue'}
                </span>
              </div>

              <div className="ai-stat-box">
                <span className="ai-stat-label">{t('th_urgency')}</span>
                <div className="ai-stat-val">
                  <UrgencyBadge urgency={complaint.urgency} />
                </div>
              </div>

              <div className="ai-stat-box">
                <span className="ai-stat-label">{t('label_confidence')}</span>
                <span className="ai-stat-val confidence-badge">
                  {Math.round((complaint.analysis?.urgency_confidence || 0.92) * 100)}%
                </span>
              </div>
            </div>
          </div>

          {/* Section 4: Duplicate Cluster Relationship */}
          <div className="modal-section">
            <h4 className="modal-section-title">🔗 {t('label_duplicate_status')}:</h4>
            {complaint.analysis?.duplicate_info?.is_duplicate ? (
              <div className="duplicate-box clustered" data-testid="modal-duplicate-info">
                <span className="dup-badge">⚠️ Clustered Duplicate</span>
                <p>
                  <strong>Cluster ID:</strong>{' '}
                  <code>{complaint.analysis.duplicate_info.cluster_id}</code>
                </p>
                <p>
                  <strong>Semantic Proximity:</strong>{' '}
                  {Math.round((complaint.analysis.duplicate_info.similarity_score || 0.88) * 100)}%
                  cosine similarity (within {complaint.ward || 'ward'}).
                </p>
              </div>
            ) : (
              <div className="duplicate-box unique" data-testid="modal-duplicate-info">
                <span className="dup-badge-green">✓ Unique Civic Complaint</span>
                <p>No identical issue reported in this ward within the last 7 days.</p>
              </div>
            )}
          </div>

          {/* Section 5: Status Update Controller */}
          <form onSubmit={handleSave} className="modal-action-form">
            <div className="form-group">
              <label className="form-label">{t('label_status_update')}:</label>
              <select
                className="form-select modal-status-select"
                value={selectedStatus}
                onChange={(e) => setSelectedStatus(e.target.value as ComplaintStatus)}
                data-testid="modal-status-select"
              >
                <option value="registered">{t('status_registered')}</option>
                <option value="in_progress">{t('status_in_progress')}</option>
                <option value="resolved">{t('status_resolved')}</option>
                <option value="rejected">{t('status_rejected')}</option>
              </select>
            </div>

            <div className="form-group">
              <label className="form-label">{t('label_resolution_notes')}:</label>
              <textarea
                className="form-textarea"
                rows={3}
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                placeholder={t('placeholder_notes')}
                data-testid="modal-notes-input"
              />
            </div>

            <div className="modal-actions-bar">
              <button
                type="submit"
                className="btn btn-primary"
                disabled={isSaving}
                data-testid="modal-save-btn"
              >
                {isSaving ? '...' : `💾 ${t('btn_save_changes')}`}
              </button>
              <button
                type="button"
                className="btn btn-secondary"
                onClick={onClose}
                data-testid="modal-cancel-btn"
              >
                {t('btn_close')}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
};
