import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useLanguage } from '../i18n/LanguageContext';
import { VoiceRecorder } from '../components/VoiceRecorder';
import { AIPreviewCard } from '../components/AIPreviewCard';
import { UrgencyBadge } from '../components/UrgencyBadge';
import { api, createClientFallbackAnalysis } from '../services/api';
import { Complaint, ComplaintAnalysis } from '../types';

const WARDS = [
  { id: '150', name_en: 'Ward 150 - Bellandur', name_kn: 'ವಾರ್ಡ್ ೧೫೦ - ಬೆಳ್ಳಂದೂರು' },
  { id: '174', name_en: 'Ward 174 - HSR Layout', name_kn: 'ವಾರ್ಡ್ ೧೭೪ - ಎಚ್‌ಎಸ್‌ಆರ್ ಲೇಔಟ್' },
  { id: '149', name_en: 'Ward 149 - Varthur', name_kn: 'ವಾರ್ಡ್ ೧೪೯ - ವರ್ತೂರು' },
  { id: '112', name_en: 'Ward 112 - Domlur', name_kn: 'ವಾರ್ಡ್ ೧೧೨ - ದೊಮ್ಮಲೂರು' },
  { id: '85', name_en: 'Ward 85 - Doddanekkundi', name_kn: 'ವಾರ್ಡ್ ೮೫ - ದೊಡ್ಡನೆಕ್ಕುಂದಿ' },
  { id: '177', name_en: 'Ward 177 - J.P. Nagar', name_kn: 'ವಾರ್ಡ್ ೧೭೭ - ಜೆ.ಪಿ. ನಗರ' },
  { id: '198', name_en: 'Ward 198 - Hemmigepura', name_kn: 'ವಾರ್ಡ್ ೧೯೮ - ಹೆಮ್ಮಿಗೆಪುರ' },
];

export const SubmitComplaintPage: React.FC = () => {
  const { language, t } = useLanguage();
  const navigate = useNavigate();

  const [complaintText, setComplaintText] = useState('');
  const [selectedWard, setSelectedWard] = useState('150');
  const [area, setArea] = useState('');
  const [duration, setDuration] = useState('2_3_days');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  // Live preview analysis
  const [previewAnalysis, setPreviewAnalysis] = useState<ComplaintAnalysis | null>(null);

  // Success state
  const [submittedComplaint, setSubmittedComplaint] = useState<Complaint | null>(null);
  const [copied, setCopied] = useState(false);

  // Debounced live AI feedback
  useEffect(() => {
    if (complaintText.trim().length >= 12) {
      const timer = setTimeout(() => {
        const analysis = createClientFallbackAnalysis(complaintText);
        setPreviewAnalysis(analysis);
      }, 350);
      return () => clearTimeout(timer);
    } else {
      setPreviewAnalysis(null);
    }
  }, [complaintText]);

  const handleVoiceTranscribe = (text: string) => {
    setComplaintText((prev) => (prev ? `${prev} ${text}` : text));
  };

  const handleQuickChip = (chipText: string) => {
    setComplaintText(chipText);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (complaintText.trim().length < 10) {
      setErrorMsg(t('err_required_text'));
      return;
    }

    setErrorMsg(null);
    setIsSubmitting(true);

    try {
      const wardObj = WARDS.find((w) => w.id === selectedWard);
      const wardName = wardObj ? wardObj.name_en : 'Ward 150 - Bellandur';

      const result = await api.submitComplaint({
        complaint_text: complaintText.trim(),
        language: 'kn',
        ward: wardName,
        area: area.trim(),
        duration,
      });

      setSubmittedComplaint(result.complaint);
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : t('err_api_failure');
      setErrorMsg(msg);
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleCopyId = () => {
    if (submittedComplaint?.tracking_id) {
      navigator.clipboard?.writeText(submittedComplaint.tracking_id);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  const handleReset = () => {
    setSubmittedComplaint(null);
    setComplaintText('');
    setArea('');
    setPreviewAnalysis(null);
    setErrorMsg(null);
  };

  // Common Kannada grievance suggestion chips
  const quickChips = [
    { label: '💧 ಕುಡಿಯುವ ನೀರಿನ ಸಮಸ್ಯೆ', text: 'ನಮ್ಮ ಬಡಾವಣೆಯಲ್ಲಿ ಕುಡಿಯುವ ನೀರು ಬರುತ್ತಿಲ್ಲ, ಪೈಪ್ ಲೈನ್ ಲೀಕೇಜ್ ಆಗಿದೆ ದಯವಿಟ್ಟು ಸರಿಪಡಿಸಿ.' },
    { label: '🛣️ ರಸ್ತೆ ಗುಂಡಿಗಳು', text: 'ಮುಖ್ಯರಸ್ತೆಯಲ್ಲಿ ಆಳವಾದ ಗುಂಡಿಗಳು ಬಿದ್ದಿದ್ದು ವಾಹನ ಸವಾರರಿಗೆ ಅಪಘಾತದ ಅಪಾಯವಿದೆ.' },
    { label: '💡 ಬೀದಿದೀಪ ಕೆಟ್ಟಿದೆ', text: 'ಬೀದಿದೀಪಗಳು ಕೆಟ್ಟು ಹೋಗಿದ್ದು ರಾತ್ರಿ ವೇಳೆ ಕತ್ತಲೆಯಾಗಿ ಓಡಾಡಲು ಕಷ್ಟವಾಗುತ್ತಿದೆ.' },
    { label: '🗑️ ಕಸ ವಿಲೇವಾರಿ', text: 'ರಸ್ತೆ ಬದಿಯಲ್ಲಿ ಕಸದ ರಾಶಿ ಬಿದ್ದಿದ್ದು ದುರ್ನಾತ ಬೀರುತ್ತಿದೆ, ಕಸ ವಿಲೇವಾರಿ ವಾಹನ ಬರುತ್ತಿಲ್ಲ.' },
  ];

  return (
    <div className="page-container container" data-testid="submit-page">
      {/* Hero section */}
      <section className="civic-hero">
        <h2 className="hero-title">{t('submit_title')}</h2>
        <p className="hero-subtitle">{t('submit_subtitle')}</p>
      </section>

      {/* Success Modal / Banner */}
      {submittedComplaint ? (
        <div className="success-card" data-testid="success-card">
          <div className="success-icon">✅</div>
          <h3 className="success-heading">{t('success_title')}</h3>
          <p className="success-body">{t('success_msg')}</p>

          <div className="tracking-id-box">
            <span className="tracking-label">{t('label_tracking_id')}</span>
            <div className="tracking-code-group">
              <span className="tracking-code" data-testid="tracking-id-value">
                {submittedComplaint.tracking_id}
              </span>
              <button
                type="button"
                className="btn-copy"
                onClick={handleCopyId}
                aria-label="Copy Tracking ID"
                data-testid="copy-id-btn"
              >
                {copied ? `✓ ${t('btn_copied')}` : `📋 ${t('btn_copy')}`}
              </button>
            </div>
          </div>

          <div className="submitted-summary-chips">
            <div className="summary-chip">
              <span className="chip-key">{t('ai_urgency')}:</span>
              <UrgencyBadge urgency={submittedComplaint.urgency} />
            </div>
            {submittedComplaint.ward && (
              <div className="summary-chip">
                <span className="chip-key">{t('label_ward')}:</span>
                <span className="chip-val">{submittedComplaint.ward}</span>
              </div>
            )}
          </div>

          <div className="success-actions">
            <button
              type="button"
              className="btn btn-primary"
              onClick={() => navigate(`/track?id=${submittedComplaint.tracking_id}`)}
              data-testid="track-now-btn"
            >
              🔍 {t('btn_track_now')}
            </button>
            <button
              type="button"
              className="btn btn-outline"
              onClick={handleReset}
              data-testid="submit-another-btn"
            >
              ➕ {t('btn_submit_another')}
            </button>
          </div>
        </div>
      ) : (
        <div className="grid-form-layout">
          {/* Main Form */}
          <div className="form-column">
            <form onSubmit={handleSubmit} className="grievance-form" noValidate>
              {/* Voice Input Integration */}
              <div className="form-group voice-group">
                <label className="form-label voice-label">
                  <span>🎙️ {t('voice_button_start')}</span>
                  <span className="badge-optional">{language === 'kn' ? 'ಧ್ವನಿ ಅಥವಾ ಪಠ್ಯ' : 'Voice or Text'}</span>
                </label>
                <VoiceRecorder onTranscribe={handleVoiceTranscribe} disabled={isSubmitting} />
              </div>

              {/* Quick suggestion chips */}
              <div className="quick-chips-group">
                <span className="chips-label">{language === 'kn' ? 'ತ್ವರಿತ ಆಯ್ಕೆಗಳು:' : 'Quick templates:'}</span>
                <div className="chips-list">
                  {quickChips.map((chip, idx) => (
                    <button
                      key={idx}
                      type="button"
                      className="quick-chip-btn"
                      onClick={() => handleQuickChip(chip.text)}
                    >
                      {chip.label}
                    </button>
                  ))}
                </div>
              </div>

              {/* Complaint Text Area */}
              <div className="form-group">
                <label htmlFor="complaint-text" className="form-label">
                  {t('label_complaint_text')} <span className="req-star">*</span>
                </label>
                <textarea
                  id="complaint-text"
                  name="complaint-text"
                  className="form-textarea"
                  rows={5}
                  value={complaintText}
                  onChange={(e) => setComplaintText(e.target.value)}
                  placeholder={t('placeholder_complaint_text')}
                  disabled={isSubmitting}
                  data-testid="complaint-textarea"
                  required
                />
                <div className="form-help-row">
                  <span className="char-count">{complaintText.length} ಅಕ್ಷರಗಳು</span>
                  <span className="ai-hint">⚡ AI ನೇರವಾಗಿ ಕನ್ನಡದಲ್ಲೇ ವರ್ಗೀಕರಿಸುತ್ತದೆ</span>
                </div>
              </div>

              {/* Ward and Area selection */}
              <div className="form-row-2">
                <div className="form-group">
                  <label htmlFor="ward-select" className="form-label">
                    {t('label_ward')} <span className="req-star">*</span>
                  </label>
                  <select
                    id="ward-select"
                    className="form-select"
                    value={selectedWard}
                    onChange={(e) => setSelectedWard(e.target.value)}
                    disabled={isSubmitting}
                    data-testid="ward-select"
                  >
                    {WARDS.map((w) => (
                      <option key={w.id} value={w.id}>
                        {language === 'kn' ? w.name_kn : w.name_en}
                      </option>
                    ))}
                  </select>
                </div>

                <div className="form-group">
                  <label htmlFor="area-input" className="form-label">
                    {t('label_area')}
                  </label>
                  <input
                    type="text"
                    id="area-input"
                    className="form-input"
                    value={area}
                    onChange={(e) => setArea(e.target.value)}
                    placeholder={t('placeholder_area')}
                    disabled={isSubmitting}
                    data-testid="area-input"
                  />
                </div>
              </div>

              {/* Duration of Issue */}
              <div className="form-group">
                <label className="form-label">{t('label_duration')}</label>
                <div className="duration-options">
                  {[
                    { id: 'today', labelKey: 'duration_today' as const },
                    { id: '2_3_days', labelKey: 'duration_2_3_days' as const },
                    { id: 'week', labelKey: 'duration_week' as const },
                    { id: 'month', labelKey: 'duration_month' as const },
                  ].map((dur) => (
                    <label key={dur.id} className="duration-radio-label">
                      <input
                        type="radio"
                        name="duration"
                        value={dur.id}
                        checked={duration === dur.id}
                        onChange={(e) => setDuration(e.target.value)}
                        disabled={isSubmitting}
                      />
                      <span>{t(dur.labelKey)}</span>
                    </label>
                  ))}
                </div>
              </div>

              {errorMsg && (
                <div className="form-error-alert" role="alert" data-testid="form-error-msg">
                  ⚠️ {errorMsg}
                </div>
              )}

              {/* Action Buttons */}
              <div className="form-actions">
                <button
                  type="submit"
                  className="btn btn-primary btn-submit-large"
                  disabled={isSubmitting || complaintText.trim().length === 0}
                  data-testid="submit-btn"
                >
                  {isSubmitting ? (
                    <>
                      <span className="spinner-sm"></span>
                      <span>{t('btn_submitting')}</span>
                    </>
                  ) : (
                    <>
                      <span>📨</span>
                      <span>{t('btn_submit')}</span>
                    </>
                  )}
                </button>

                <button
                  type="button"
                  className="btn btn-secondary"
                  onClick={handleReset}
                  disabled={isSubmitting || (!complaintText && !area)}
                >
                  {t('btn_clear')}
                </button>
              </div>
            </form>
          </div>

          {/* Side Preview Column */}
          <aside className="preview-column">
            <div className="preview-sticky-card">
              <h3 className="preview-sidebar-heading">
                <span>🔍 {t('ai_preview_title')}</span>
              </h3>
              <p className="preview-sidebar-desc">
                {language === 'kn'
                  ? 'ನೀವು ಬರೆಯುತ್ತಿರುವಂತೆ ನೈಜ ಸಮಯದಲ್ಲಿ AI ಇಲಾಖೆ ಮತ್ತು ತುರ್ತು ಸ್ಥಿತಿಯನ್ನು ಗ್ರಹಿಸುತ್ತದೆ.'
                  : 'Live heuristic detection of civic department, category, and urgency level.'}
              </p>

              <AIPreviewCard analysis={previewAnalysis} />

              <div className="civic-trust-box">
                <h4>🛡️ ಭದ್ರತೆ ಮತ್ತು ಪಾರದರ್ಶಕತೆ</h4>
                <ul>
                  <li>ಪ್ರತಿಯೊಂದು ದೂರಿಗೂ ಪ್ರತ್ಯೇಕ ಟ್ರ್ಯಾಕಿಂಗ್ ಐಡಿ ನೀಡಲಾಗುತ್ತದೆ.</li>
                  <li>ತುರ್ತು ಸಮಸ್ಯೆಗಳಿಗೆ (Critical) ೨೪ ಗಂಟೆಯೊಳಗೆ ಮುನ್ಸಿಪಲ್ ಆದ್ಯತೆ.</li>
                  <li>ಕನ್ನಡದಲ್ಲೇ ಪೂರ್ಣ ಮೇಲ್ವಿಚಾರಣೆ.</li>
                </ul>
              </div>
            </div>
          </aside>
        </div>
      )}
    </div>
  );
};
