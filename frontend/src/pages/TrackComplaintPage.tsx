import React, { useState, useEffect } from 'react';
import { useSearchParams } from 'react-router-dom';
import { useLanguage } from '../i18n/LanguageContext';
import { UrgencyBadge } from '../components/UrgencyBadge';
import { api } from '../services/api';
import { Complaint, ComplaintStatus } from '../types';
import { formatDateTime, getDepartmentDisplayName, getStatusDisplayName } from '../utils/formatters';

export const TrackComplaintPage: React.FC = () => {
  const { language, t } = useLanguage();
  const [searchParams, setSearchParams] = useSearchParams();

  const rawQuery = searchParams.get('id') || '';
  const queryId = (rawQuery === 'undefined' || rawQuery === 'null') ? '' : rawQuery;
  const [trackingInput, setTrackingInput] = useState(queryId);
  const [complaint, setComplaint] = useState<Complaint | null>(null);
  const [isSearching, setIsSearching] = useState(false);
  const [notFound, setNotFound] = useState(false);

  const fetchComplaint = async (id: string) => {
    const clean = id.trim();
    if (!clean || clean === 'undefined' || clean === 'null') return;
    setIsSearching(true);
    setNotFound(false);
    try {
      const data = await api.getComplaint(clean);
      if (data) {
        setComplaint(data);
        setNotFound(false);
      } else {
        setComplaint(null);
        setNotFound(true);
      }
    } catch {
      setComplaint(null);
      setNotFound(true);
    } finally {
      setIsSearching(false);
    }
  };

  useEffect(() => {
    if (queryId && queryId.trim() && queryId !== 'undefined') {
      setTrackingInput(queryId);
      fetchComplaint(queryId);
    } else {
      setTrackingInput('');
      setComplaint(null);
      setNotFound(false);
    }
  }, [queryId]);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (trackingInput.trim()) {
      setSearchParams({ id: trackingInput.trim() });
      fetchComplaint(trackingInput.trim());
    }
  };

  const statusSteps: { status: ComplaintStatus; label_kn: string; label_en: string }[] = [
    { status: 'registered', label_kn: 'ದಾಖಲಾಗಿದೆ', label_en: 'Registered' },
    { status: 'in_progress', label_kn: 'ಪರಿಶೀಲನೆಯಲ್ಲಿದೆ', label_en: 'Under Review' },
    { status: 'resolved', label_kn: 'ಪರಿಹರಿಸಲಾಗಿದೆ', label_en: 'Resolved' },
  ];

  const getStepState = (stepStatus: ComplaintStatus, currentStatus: ComplaintStatus) => {
    const normStatus = (currentStatus as string) === 'submitted' ? 'registered' : currentStatus;

    if (normStatus === 'rejected') {
      return stepStatus === 'registered' ? 'completed' : 'inactive';
    }

    if (normStatus === 'resolved') {
      return 'completed';
    }

    const order: Record<ComplaintStatus, number> = {
      registered: 1,
      in_progress: 2,
      resolved: 3,
      rejected: 0,
    };
    const currentOrder = order[normStatus] || 1;
    const thisOrder = order[stepStatus];

    if (currentOrder > thisOrder) return 'completed';
    if (currentOrder === thisOrder) return 'active';
    return 'inactive';
  };

  return (
    <div className="page-container container" data-testid="track-page">
      <section className="civic-hero">
        <h2 className="hero-title">{t('track_title')}</h2>
        <p className="hero-subtitle">{t('track_subtitle')}</p>
      </section>

      {/* Search Input Box */}
      <div className="track-search-card">
        <form onSubmit={handleSearch} className="track-search-form">
          <div className="track-input-group">
            <span className="search-icon">🔍</span>
            <input
              type="text"
              className="track-input"
              value={trackingInput}
              onChange={(e) => setTrackingInput(e.target.value)}
              placeholder={t('placeholder_tracking_input')}
              data-testid="track-search-input"
            />
            <button
              type="submit"
              className="btn btn-primary btn-track-search"
              disabled={isSearching || !trackingInput.trim()}
              data-testid="track-search-btn"
            >
              {isSearching ? '...' : t('btn_search')}
            </button>
          </div>
        </form>
      </div>

      {/* Not Found Alert */}
      {notFound && (
        <div className="alert-notfound" data-testid="not-found-alert">
          <p>⚠️ {t('track_not_found')}</p>
        </div>
      )}

      {/* Complaint Details Card */}
      {complaint && (
        <div className="complaint-detail-card" data-testid="complaint-details-card">
          <div className="detail-header">
            <div>
              <span className="detail-tag">{complaint.tracking_id}</span>
              <h3 className="detail-title">
                {getDepartmentDisplayName(complaint, language)}
              </h3>
            </div>
            <div className="detail-header-badges">
              <UrgencyBadge urgency={complaint.urgency} />
              <span className={`status-pill status-${complaint.status}`}>
                {getStatusDisplayName(complaint.status, language)}
              </span>
            </div>
          </div>

          {/* Stepper */}
          <div className="progress-stepper" aria-label="Grievance Progress">
            {statusSteps.map((step, idx) => {
              const state = getStepState(step.status, complaint.status);
              return (
                <div key={idx} className={`stepper-step ${state}`}>
                  <div className="step-circle">
                    {state === 'completed' ? '✓' : idx + 1}
                  </div>
                  <div className="step-label">
                    {language === 'kn' ? step.label_kn : step.label_en}
                  </div>
                </div>
              );
            })}
          </div>

          {/* Details Grid */}
          <div className="detail-grid">
            <div className="detail-item">
              <span className="item-label">{t('label_ward')}:</span>
              <span className="item-val">{complaint.ward || 'Ward 150 - Bellandur'}</span>
            </div>
            {complaint.area && (
              <div className="detail-item">
                <span className="item-label">{t('label_area')}:</span>
                <span className="item-val">{complaint.area}</span>
              </div>
            )}
            <div className="detail-item">
              <span className="item-label">ದಿನಾಂಕ (Date):</span>
              <span className="item-val">
                {formatDateTime(complaint.created_at, language)}
              </span>
            </div>
          </div>

          {/* Complaint Text */}
          <div className="detail-section">
            <h4 className="section-title">ಮೂಲ ದೂರು (Original Grievance Text):</h4>
            <div className="complaint-text-box">{complaint.complaint_text}</div>
          </div>

          {/* Bilingual AI Summaries */}
          {(complaint.summary_kn || complaint.summary_en) && (
            <div className="detail-summaries-grid">
              {complaint.summary_kn && (
                <div className="summary-card-kn">
                  <h5 className="summary-heading">ಕನ್ನಡ ಸಾರಾಂಶ (TextRank Extractive):</h5>
                  <p className="summary-content">{complaint.summary_kn}</p>
                </div>
              )}
              {complaint.summary_en && (
                <div className="summary-card-en">
                  <h5 className="summary-heading">Administrative Brief (English):</h5>
                  <p className="summary-content">{complaint.summary_en}</p>
                </div>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
};
