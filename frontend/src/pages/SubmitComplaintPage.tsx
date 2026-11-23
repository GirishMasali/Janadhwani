import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useLanguage } from '../i18n/LanguageContext';
import { VoiceRecorder } from '../components/VoiceRecorder';
import { AIPreviewCard } from '../components/AIPreviewCard';
import { UrgencyBadge } from '../components/UrgencyBadge';
import { api, createClientFallbackAnalysis } from '../services/api';
import { Complaint, ComplaintAnalysis } from '../types';
import { formatDateTime } from '../utils/formatters';

const WARDS = [
  { id: '153', name_en: 'Ward 153 - Jayanagar', name_kn: 'ವಾರ್ಡ್ ೧೫೩ - ಜಯನಗರ' },
  { id: '107', name_en: 'Ward 107 - Rajajinagar', name_kn: 'ವಾರ್ಡ್ ೧೦೭ - ರಾಜಾಜಿನಗರ' },
  { id: '65', name_en: 'Ward 65 - Malleshwaram', name_kn: 'ವಾರ್ಡ್ ೬೫ - ಮಲ್ಲೇಶ್ವರಂ' },
  { id: '114', name_en: 'Ward 114 - Indiranagar', name_kn: 'ವಾರ್ಡ್ ೧೧೪ - ಇಂದಿರಾನಗರ' },
  { id: '151', name_en: 'Ward 151 - Koramangala', name_kn: 'ವಾರ್ಡ್ ೧೫೧ - ಕೋರಮಂಗಲ' },
  { id: '174', name_en: 'Ward 174 - HSR Layout', name_kn: 'ವಾರ್ಡ್ ೧೭೪ - ಎಚ್‌ಎಸ್‌ಆರ್ ಲೇಔಟ್' },
  { id: '150', name_en: 'Ward 150 - Bellandur', name_kn: 'ವಾರ್ಡ್ ೧೫೦ - ಬೆಳ್ಳಂದೂರು' },
  { id: '92', name_en: 'Ward 92 - Shivajinagar', name_kn: 'ವಾರ್ಡ್ ೯೨ - ಶಿವಾಜಿನಗರ' },
  { id: '149', name_en: 'Ward 149 - Varthur', name_kn: 'ವಾರ್ಡ್ ೧೪೯ - ವರ್ತೂರು' },
  { id: '112', name_en: 'Ward 112 - Domlur', name_kn: 'ವಾರ್ಡ್ ೧೧೨ - ದೊಮ್ಮಲೂರು' },
  { id: '85', name_en: 'Ward 85 - Doddanekkundi', name_kn: 'ವಾರ್ಡ್ ೮೫ - ದೊಡ್ಡನೆಕ್ಕುಂದಿ' },
  { id: '177', name_en: 'Ward 177 - J.P. Nagar', name_kn: 'ವಾರ್ಡ್ ೧೭೭ - ಜೆ.ಪಿ. ನಗರ' },
  { id: '198', name_en: 'Ward 198 - Hemmigepura', name_kn: 'ವಾರ್ಡ್ ೧೯೮ - ಹೆಮ್ಮಿಗೆಪುರ' },
  { id: '21', name_en: 'Ward 21 - Hebbal', name_kn: 'ವಾರ್ಡ್ ೨೧ - ಹೆಬ್ಬಾಳ' },
  { id: '4', name_en: 'Ward 4 - Yelahanka', name_kn: 'ವಾರ್ಡ್ ೪ - ಯಲಹಂಕ' },
  { id: '176', name_en: 'Ward 176 - BTM Layout', name_kn: 'ವಾರ್ಡ್ ೧೭೬ - ಬಿಟಿಎಂ ಲೇಔಟ್' },
];

export const SubmitComplaintPage: React.FC = () => {
  const { language, t } = useLanguage();
  const navigate = useNavigate();

  const [complaintText, setComplaintText] = useState('');
  const [selectedWard, setSelectedWard] = useState('153');
  const [area, setArea] = useState('');
  const [autoDetectedLoc, setAutoDetectedLoc] = useState<string | null>(null);
  const [duration, setDuration] = useState('2_3_days');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  // Live preview analysis
  const [previewAnalysis, setPreviewAnalysis] = useState<ComplaintAnalysis | null>(null);

  // Success state
  const [submittedComplaint, setSubmittedComplaint] = useState<Complaint | null>(null);
  const [copied, setCopied] = useState(false);

  // Auto-detect locality from Kannada text
  useEffect(() => {
    const textLower = complaintText.toLowerCase();
    if (/ಜಯನಗರ|jayanagar/i.test(textLower)) {
      setSelectedWard('153');
      setArea('Jayanagar');
      setAutoDetectedLoc('ಜಯನಗರ (Jayanagar - Ward 153)');
    } else if (/ರಾಜಾಜಿನಗರ|rajajinagar/i.test(textLower)) {
      setSelectedWard('107');
      setArea('Rajajinagar');
      setAutoDetectedLoc('ರಾಜಾಜಿನಗರ (Rajajinagar - Ward 107)');
    } else if (/ಮಲ್ಲೇಶ್ವರಂ|ಮಲ್ಲೇಶ್ವರ|malleshwaram/i.test(textLower)) {
      setSelectedWard('65');
      setArea('Malleshwaram');
      setAutoDetectedLoc('ಮಲ್ಲೇಶ್ವರಂ (Malleshwaram - Ward 65)');
    } else if (/ಇಂದಿರಾನಗರ|indiranagar/i.test(textLower)) {
      setSelectedWard('114');
      setArea('Indiranagar');
      setAutoDetectedLoc('ಇಂದಿರಾನಗರ (Indiranagar - Ward 114)');
    } else if (/ಕೋರಮಂಗಲ|koramangala/i.test(textLower)) {
      setSelectedWard('151');
      setArea('Koramangala');
      setAutoDetectedLoc('ಕೋರಮಂಗಲ (Koramangala - Ward 151)');
    } else if (/ಎಚ್‌ಎಸ್‌ಆರ್|hsr/i.test(textLower)) {
      setSelectedWard('174');
      setArea('HSR Layout');
      setAutoDetectedLoc('HSR Layout (Ward 174)');
    } else if (/ಬೆಳ್ಳಂದೂರು|bellandur/i.test(textLower)) {
      setSelectedWard('150');
      setArea('Bellandur');
      setAutoDetectedLoc('ಬೆಳ್ಳಂದೂರು (Bellandur - Ward 150)');
    } else if (/ಶಿವಾಜಿನಗರ|shivajinagar/i.test(textLower)) {
      setSelectedWard('92');
      setArea('Shivajinagar');
      setAutoDetectedLoc('ಶಿವಾಜಿನಗರ (Shivajinagar - Ward 92)');
    } else if (/ಹೆಬ್ಬಾಳ|hebbal/i.test(textLower)) {
      setSelectedWard('21');
      setArea('Hebbal');
      setAutoDetectedLoc('ಹೆಬ್ಬಾಳ (Hebbal - Ward 21)');
    } else if (/ಯಲಹಂಕ|yelahanka/i.test(textLower)) {
      setSelectedWard('4');
      setArea('Yelahanka');
      setAutoDetectedLoc('ಯಲಹಂಕ (Yelahanka - Ward 4)');
    } else {
      setAutoDetectedLoc(null);
    }
  }, [complaintText]);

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
    if (!text || !text.trim()) return;
    // Replace complaint text with the freshly spoken sentence
    setComplaintText(text.trim());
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
    const trId = submittedComplaint?.tracking_id || (submittedComplaint?.id ? `JD-2026-${submittedComplaint.id.slice(0, 8).toUpperCase()}` : '');
    if (trId) {
      navigator.clipboard?.writeText(trId);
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
                {submittedComplaint.tracking_id || (submittedComplaint.id ? `JD-2026-${submittedComplaint.id.slice(0, 8).toUpperCase()}` : 'JD-2026-REGISTERED')}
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
            {submittedComplaint.created_at && (
              <div className="summary-chip">
                <span className="chip-key">📅 {language === 'kn' ? 'ದಾಖಲಾದ ಸಮಯ' : 'Registered'}:</span>
                <span className="chip-val">{formatDateTime(submittedComplaint.created_at, language)}</span>
              </div>
            )}
          </div>

          <div className="success-actions">
            <button
              type="button"
              className="btn btn-primary"
              onClick={() => {
                const trId = submittedComplaint.tracking_id || (submittedComplaint.id ? `JD-2026-${submittedComplaint.id.slice(0, 8).toUpperCase()}` : '');
                navigate(`/track?id=${encodeURIComponent(trId)}`);
              }}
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
                  {complaintText.length > 0 && (
                    <button
                      type="button"
                      onClick={() => {
                        setComplaintText('');
                        setArea('');
                        setAutoDetectedLoc(null);
                      }}
                      className="text-xs text-rose-600 hover:text-rose-700 font-medium underline cursor-pointer"
                      style={{ marginLeft: 'auto', background: 'none', border: 'none' }}
                      data-testid="clear-text-btn"
                    >
                      {language === 'kn' ? '🗑️ ಪಠ್ಯ ಅಳಿಸಿ' : '🗑️ Clear Text'}
                    </button>
                  )}
                  <span className="ai-hint">⚡ AI ನೇರವಾಗಿ ಕನ್ನಡದಲ್ಲೇ ವರ್ಗೀಕರಿಸುತ್ತದೆ</span>
                </div>
                {autoDetectedLoc && (
                  <div className="mt-2 py-1 px-2.5 bg-emerald-50 border border-emerald-300 rounded text-xs text-emerald-800 flex items-center gap-1.5 font-medium">
                    <span>📍</span>
                    <span>
                      {language === 'kn' ? 'ಸ್ವಯಂಚಾಲಿತವಾಗಿ ಪತ್ತೆಯಾದ ಪ್ರದೇಶ:' : 'Auto-detected location:'}{' '}
                      <strong>{autoDetectedLoc}</strong>
                    </span>
                  </div>
                )}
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
