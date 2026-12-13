import React, { useState, useEffect } from 'react';
import { useSearchParams } from 'react-router-dom';
import { Search, CheckCircle2, Clock, Star, AlertCircle } from 'lucide-react';
import { useLanguage } from '../i18n/LanguageContext';
import { UrgencyBadge } from '../components/UrgencyBadge';
import { PageHeader } from '../components/ui/PageHeader';
import { GrievanceStatusBadge } from '../components/ui/GrievanceStatusBadge';
import { LoadingSkeleton } from '../components/ui/LoadingSkeleton';
import { EmptyState } from '../components/ui/EmptyState';
import { useNotification } from '../components/ui/NotificationContext';
import { api } from '../services/api';
import { Complaint } from '../types';
import { formatDateTime, getDepartmentDisplayName } from '../utils/formatters';

interface TimelineEvent {
  key: string;
  title_kn: string;
  title_en: string;
  detail?: string | null;
  timestamp?: string;
}

export const TrackComplaintPage: React.FC = () => {
  const { language, t } = useLanguage();
  const { notify } = useNotification();
  const [searchParams, setSearchParams] = useSearchParams();

  const rawQuery = searchParams.get('id') || '';
  const queryId = rawQuery === 'undefined' || rawQuery === 'null' ? '' : rawQuery;
  const [trackingInput, setTrackingInput] = useState(queryId);
  const [complaint, setComplaint] = useState<Complaint | null>(null);
  const [isSearching, setIsSearching] = useState(false);
  const [notFound, setNotFound] = useState(false);

  // Feedback form state
  const [rating, setRating] = useState<number>(5);
  const [feedbackComment, setFeedbackComment] = useState('');
  const [isSubmittingFeedback, setIsSubmittingFeedback] = useState(false);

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

  const handleFeedbackSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!complaint) return;
    setIsSubmittingFeedback(true);
    try {
      const saved = await api.submitFeedback(complaint.id, rating, feedbackComment.trim() || undefined);
      setComplaint({ ...complaint, feedback: saved });
      notify({
        type: 'success',
        message:
          language === 'kn'
            ? 'ನಿಮ್ಮ ಪ್ರತಿಕ್ರಿಯೆಯನ್ನು ಯಶಸ್ವಿಯಾಗಿ ದಾಖಲಿಸಲಾಗಿದೆ.'
            : 'Your feedback has been recorded. Thank you!',
      });
    } catch (err: any) {
      notify({
        type: 'error',
        message: err?.message || (language === 'kn' ? 'ಪ್ರತಿಕ್ರಿಯೆ ಸಲ್ಲಿಸಲು ವಿಫಲವಾಗಿದೆ.' : 'Could not submit feedback.'),
      });
    } finally {
      setIsSubmittingFeedback(false);
    }
  };

  // Build event-driven vertical timeline showing ONLY events that actually occurred
  const buildOccurredTimeline = (c: Complaint): TimelineEvent[] => {
    const events: TimelineEvent[] = [];
    const deptName = getDepartmentDisplayName(c, language);

    events.push({
      key: 'submitted',
      title_kn: 'ದೂರು ದಾಖಲಾಗಿದೆ',
      title_en: 'Grievance Submitted',
      detail: `${c.tracking_id} • ${c.ward || 'Bengaluru'}`,
      timestamp: c.created_at,
    });

    if (c.department_id || c.department_code || c.analysis) {
      events.push({
        key: 'ai_classified',
        title_kn: 'AI ವಿಶ್ಲೇಷಣೆ ಮತ್ತು ಇಲಾಖೆ ಗುರುತಿಸುವಿಕೆ ಪೂರ್ಣಗೊಂಡಿದೆ',
        title_en: 'AI Classification & Department Identified',
        detail: deptName,
        timestamp: c.created_at,
      });
    }

    const historyAsc = [...(c.status_history || [])].sort(
      (a, b) => new Date(a.created_at).getTime() - new Date(b.created_at).getTime()
    );

    const seenTransitions = new Set<string>();
    for (const h of historyAsc) {
      const st = (h.new_status || '').toLowerCase();
      if (st === 'submitted' || st === 'registered') continue;
      const dedupeKey = `${st}-${h.created_at}`;
      if (seenTransitions.has(dedupeKey)) continue;
      seenTransitions.add(dedupeKey);

      if (st === 'acknowledged') {
        events.push({
          key: `ack-${h.id}`,
          title_kn: 'ಸಂಬಂಧಪಟ್ಟ ಅಧಿಕಾರಿ ದೂರನ್ನು ಸ್ವೀಕರಿಸಿದ್ದಾರೆ',
          title_en: 'Assigned & Acknowledged by Responsible Authority',
          detail: h.comment,
          timestamp: h.created_at,
        });
      } else if (st === 'in_progress') {
        events.push({
          key: `prog-${h.id}`,
          title_kn: 'ಅಧಿಕಾರಿಗಳ ಪರಿಶೀಲನೆ ಮತ್ತು ಕ್ರಮ ಪ್ರಾರಂಭವಾಗಿದೆ',
          title_en: 'Officer Action Initiated',
          detail: h.comment,
          timestamp: h.created_at,
        });
      } else if (st === 'escalated') {
        events.push({
          key: `esc-${h.id}`,
          title_kn: 'ಉನ್ನತ ಅಧಿಕಾರಿಗಳಿಗೆ ವರ್ಗಾಯಿಸಲಾಗಿದೆ',
          title_en: 'Escalated for Priority Action',
          detail: h.comment,
          timestamp: h.created_at,
        });
      } else if (st === 'resolved') {
        events.push({
          key: `res-${h.id}`,
          title_kn: 'ಪರಿಹಾರ ಸಲ್ಲಿಸಲಾಗಿದೆ',
          title_en: 'Resolution Submitted',
          detail: h.comment,
          timestamp: h.created_at,
        });
      } else if (st === 'closed') {
        events.push({
          key: `closed-${h.id}`,
          title_kn: 'ದೂರು ಮುಕ್ತಾಯಗೊಂಡಿದೆ',
          title_en: 'Grievance Closed',
          detail: h.comment,
          timestamp: h.created_at,
        });
      } else if (st === 'rejected') {
        events.push({
          key: `rej-${h.id}`,
          title_kn: 'ದೂರು ತಿರಸ್ಕರಿಸಲಾಗಿದೆ',
          title_en: 'Grievance Rejected',
          detail: h.comment,
          timestamp: h.created_at,
        });
      }
    }

    // Fallback if status was updated without status_history rows
    const norm = (c.status || '').toLowerCase();
    if (historyAsc.length <= 1 && (norm === 'in_progress' || norm === 'resolved' || norm === 'closed')) {
      events.push({
        key: `fallback-${norm}`,
        title_kn: norm === 'resolved' ? 'ಪರಿಹಾರ ಸಲ್ಲಿಸಲಾಗಿದೆ' : 'ಅಧಿಕಾರಿಗಳ ಕ್ರಮ ಪ್ರಾರಂಭವಾಗಿದೆ',
        title_en: norm === 'resolved' ? 'Resolution Submitted' : 'Officer Action Initiated',
        timestamp: c.updated_at,
      });
    }

    if (c.feedback) {
      events.push({
        key: 'citizen_feedback',
        title_kn: 'ನಾಗರಿಕರ ಪ್ರತಿಕ್ರಿಯೆ ದಾಖಲಾಗಿದೆ',
        title_en: 'Citizen Satisfaction Feedback Recorded',
        detail: `${c.feedback.rating}/5 ★`,
        timestamp: c.feedback.created_at,
      });
    }

    return events;
  };

  const timelineEvents = complaint ? buildOccurredTimeline(complaint) : [];
  const isResolved =
    complaint && (complaint.status === 'resolved' || complaint.status === 'closed');

  return (
    <div className="page-container container" data-testid="track-page">
      <PageHeader
        eyebrow={language === 'kn' ? 'ಸ್ಥಿತಿ ಪರಿಶೀಲನೆ' : 'Grievance Tracking'}
        title={t('track_title')}
        subtitle={t('track_subtitle')}
      />

      {/* Search Input Box */}
      <div className="track-search-card">
        <form onSubmit={handleSearch} className="track-search-form">
          <div className="track-input-group">
            <Search size={18} className="search-icon-svg" aria-hidden="true" />
            <input
              type="text"
              className="track-input"
              value={trackingInput}
              onChange={(e) => setTrackingInput(e.target.value)}
              placeholder={t('placeholder_tracking_input')}
              data-testid="track-search-input"
              aria-label={t('label_tracking_id')}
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

      {isSearching && <LoadingSkeleton variant="card" count={2} />}

      {notFound && !isSearching && (
        <div data-testid="not-found-alert">
          <EmptyState
            icon={<AlertCircle size={30} />}
            title={language === 'kn' ? 'ದೂರು ಕಂಡುಬಂದಿಲ್ಲ' : 'Grievance Not Found'}
            description={t('track_not_found')}
          />
        </div>
      )}

      {complaint && !isSearching && (
        <div className="complaint-detail-card" data-testid="complaint-details-card">
          <div className="detail-header">
            <div>
              <span className="detail-tag">{complaint.tracking_id}</span>
              <h3 className="detail-title">{getDepartmentDisplayName(complaint, language)}</h3>
            </div>
            <div className="detail-header-badges">
              <UrgencyBadge urgency={complaint.urgency} />
              <GrievanceStatusBadge status={complaint.status} />
            </div>
          </div>

          {/* Event-Driven Vertical Timeline */}
          <div className="vertical-timeline-section">
            <h4 className="section-title">
              {language === 'kn' ? 'ದೂರು ಪರಿಹಾರದ ಹಂತಗಳು' : 'Grievance Lifecycle Timeline'}
            </h4>
            <ol className="vertical-timeline" data-testid="vertical-timeline">
              {timelineEvents.map((ev, index) => {
                const isLatest = index === timelineEvents.length - 1;
                return (
                  <li key={ev.key} className={`timeline-item ${isLatest ? 'latest' : ''}`}>
                    <div className="timeline-marker" aria-hidden="true">
                      {isLatest ? <Clock size={14} /> : <CheckCircle2 size={14} />}
                    </div>
                    <div className="timeline-content">
                      <div className="timeline-header-row">
                        <strong className="timeline-title">
                          {language === 'kn' ? ev.title_kn : ev.title_en}
                        </strong>
                        {ev.timestamp && (
                          <span className="timeline-time">{formatDateTime(ev.timestamp, language)}</span>
                        )}
                      </div>
                      {ev.detail && <p className="timeline-detail">{ev.detail}</p>}
                    </div>
                  </li>
                );
              })}
            </ol>
          </div>

          {/* Details Grid */}
          <div className="detail-grid">
            <div className="detail-item">
              <span className="item-label">{t('label_ward')}:</span>
              <span className="item-val">{complaint.ward || 'Bengaluru'}</span>
            </div>
            {complaint.area && (
              <div className="detail-item">
                <span className="item-label">{t('label_area')}:</span>
                <span className="item-val">{complaint.area}</span>
              </div>
            )}
            <div className="detail-item">
              <span className="item-label">{language === 'kn' ? 'ದಿನಾಂಕ:' : 'Submitted Date:'}</span>
              <span className="item-val">{formatDateTime(complaint.created_at, language)}</span>
            </div>
          </div>

          {/* Original Kannada Complaint Text */}
          <div className="detail-section">
            <h4 className="section-title">
              {language === 'kn' ? 'ಮೂಲ ದೂರು' : 'Original Grievance Text (Kannada)'}:
            </h4>
            <div className="complaint-text-box">{complaint.complaint_text}</div>
          </div>

          {/* Bilingual Summaries */}
          {(complaint.summary_kn || complaint.summary_en) && (
            <div className="detail-summaries-grid">
              {complaint.summary_kn && (
                <div className="summary-card-kn">
                  <h5 className="summary-heading">ಕನ್ನಡ ಸಾರಾಂಶ (TextRank):</h5>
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

          {/* Citizen Feedback & Resolution Rating */}
          {isResolved && (
            <div className="feedback-section-card" data-testid="citizen-feedback-section">
              <h4 className="section-title">
                {language === 'kn' ? 'ಪರಿಹಾರದ ಕುರಿತು ನಾಗರಿಕರ ಪ್ರತಿಕ್ರಿಯೆ' : 'Resolution Feedback & Satisfaction Rating'}
              </h4>
              {complaint.feedback ? (
                <div className="feedback-recorded-box" data-testid="feedback-recorded">
                  <div className="feedback-stars-display" aria-label={`Rated ${complaint.feedback.rating} out of 5`}>
                    {[1, 2, 3, 4, 5].map((n) => (
                      <Star
                        key={n}
                        size={18}
                        className={n <= complaint.feedback!.rating ? 'star-filled' : 'star-empty'}
                      />
                    ))}
                    <span className="rating-text">{complaint.feedback.rating}/5</span>
                  </div>
                  {complaint.feedback.comment && (
                    <p className="feedback-comment-text">{complaint.feedback.comment}</p>
                  )}
                </div>
              ) : (
                <form onSubmit={handleFeedbackSubmit} className="feedback-form">
                  <div className="star-picker" role="group" aria-label="Satisfaction rating">
                    {[1, 2, 3, 4, 5].map((n) => (
                      <button
                        key={n}
                        type="button"
                        className={`star-btn ${n <= rating ? 'active' : ''}`}
                        onClick={() => setRating(n)}
                        aria-label={`${n} stars`}
                        data-testid={`rating-star-${n}`}
                      >
                        <Star size={20} />
                      </button>
                    ))}
                  </div>
                  <textarea
                    className="form-textarea"
                    rows={3}
                    value={feedbackComment}
                    onChange={(e) => setFeedbackComment(e.target.value)}
                    placeholder={
                      language === 'kn'
                        ? 'ಪರಿಹಾರದ ಗುಣಮಟ್ಟದ ಕುರಿತು ನಿಮ್ಮ ಅಭಿಪ್ರಾಯವನ್ನು ಬರೆಯಿರಿ (ಐಚ್ಛಿಕ)...'
                        : 'Share your feedback on the municipal resolution (optional)...'
                    }
                    data-testid="feedback-comment-input"
                  />
                  <button
                    type="submit"
                    className="btn btn-primary btn-sm"
                    disabled={isSubmittingFeedback}
                    data-testid="submit-feedback-btn"
                  >
                    {isSubmittingFeedback
                      ? language === 'kn'
                        ? 'ಸಲ್ಲಿಸಲಾಗುತ್ತಿದೆ...'
                        : 'Submitting...'
                      : language === 'kn'
                      ? 'ಪ್ರತಿಕ್ರಿಯೆ ಸಲ್ಲಿಸಿ'
                      : 'Submit Feedback'}
                  </button>
                </form>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
};
