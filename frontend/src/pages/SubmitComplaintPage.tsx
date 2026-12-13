import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  CheckCircle2,
  Copy,
  Check,
  SearchCheck,
  MapPin,
  FileText,
  Sparkles,
  Edit3,
  Send,
} from 'lucide-react';
import { useLanguage } from '../i18n/LanguageContext';
import { VoiceRecorder } from '../components/VoiceRecorder';
import { AIPreviewCard } from '../components/AIPreviewCard';
import { UrgencyBadge } from '../components/UrgencyBadge';
import { PageHeader } from '../components/ui/PageHeader';
import { GrievanceStatusBadge } from '../components/ui/GrievanceStatusBadge';
import { useNotification } from '../components/ui/NotificationContext';
import { api } from '../services/api';
import { Complaint, ComplaintAnalysis, WardOption } from '../types';
import { formatDateTime, getDepartmentDisplayName } from '../utils/formatters';

const DEFAULT_WARDS: WardOption[] = [
  { id: '153', name_en: 'Ward 153 - Jayanagar', name_kn: 'ವಾರ್ಡ್ ೧೫೩ - ಜಯನಗರ', area_en: 'Jayanagar' },
  { id: '107', name_en: 'Ward 107 - Rajajinagar', name_kn: 'ವಾರ್ಡ್ ೧೦೭ - ರಾಜಾಜಿನಗರ', area_en: 'Rajajinagar' },
  { id: '65', name_en: 'Ward 65 - Malleshwaram', name_kn: 'ವಾರ್ಡ್ ೬೫ - ಮಲ್ಲೇಶ್ವರಂ', area_en: 'Malleshwaram' },
  { id: '114', name_en: 'Ward 114 - Indiranagar', name_kn: 'ವಾರ್ಡ್ ೧೧೪ - ಇಂದಿರಾನಗರ', area_en: 'Indiranagar' },
  { id: '151', name_en: 'Ward 151 - Koramangala', name_kn: 'ವಾರ್ಡ್ ೧೫೧ - ಕೋರಮಂಗಲ', area_en: 'Koramangala' },
  { id: '174', name_en: 'Ward 174 - HSR Layout', name_kn: 'ವಾರ್ಡ್ ೧೭೪ - ಎಚ್‌ಎಸ್‌ಆರ್ ಲೇಔಟ್', area_en: 'HSR Layout' },
  { id: '150', name_en: 'Ward 150 - Bellandur', name_kn: 'ವಾರ್ಡ್ ೧೫೦ - ಬೆಳ್ಳಂದೂರು', area_en: 'Bellandur' },
  { id: '92', name_en: 'Ward 92 - Shivajinagar', name_kn: 'ವಾರ್ಡ್ ೯೨ - ಶಿವಾಜಿನಗರ', area_en: 'Shivajinagar' },
  { id: '149', name_en: 'Ward 149 - Varthur', name_kn: 'ವಾರ್ಡ್ ೧೪೯ - ವರ್ತೂರು', area_en: 'Varthur' },
  { id: '112', name_en: 'Ward 112 - Domlur', name_kn: 'ವಾರ್ಡ್ ೧೧೨ - ದೊಮ್ಮಲೂರು', area_en: 'Domlur' },
  { id: '21', name_en: 'Ward 21 - Hebbal', name_kn: 'ವಾರ್ಡ್ ೨೧ - ಹೆಬ್ಬಾಳ', area_en: 'Hebbal' },
  { id: '4', name_en: 'Ward 4 - Yelahanka', name_kn: 'ವಾರ್ಡ್ ೪ - ಯಲಹಂಕ', area_en: 'Yelahanka' },
];

export const SubmitComplaintPage: React.FC = () => {
  const { language, t } = useLanguage();
  const { notify } = useNotification();
  const navigate = useNavigate();

  const [wards, setWards] = useState<WardOption[]>(DEFAULT_WARDS);
  const [complaintText, setComplaintText] = useState('');
  const [selectedWard, setSelectedWard] = useState('153');
  const [area, setArea] = useState('');
  const [address, setAddress] = useState('');
  const [autoDetectedLoc, setAutoDetectedLoc] = useState<string | null>(null);
  const [duration, setDuration] = useState('2_3_days');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isReviewing, setIsReviewing] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const [previewAnalysis, setPreviewAnalysis] = useState<ComplaintAnalysis | null>(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);

  const [submittedComplaint, setSubmittedComplaint] = useState<Complaint | null>(null);
  const [copied, setCopied] = useState(false);

  // Load real wards from backend gazetteer
  useEffect(() => {
    let mounted = true;
    api.getWards().then((loaded) => {
      if (mounted && loaded.length > 0) {
        setWards(loaded);
      }
    });
    return () => {
      mounted = false;
    };
  }, []);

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

  // Debounced live AI feedback via backend /api/complaints/preview
  useEffect(() => {
    if (complaintText.trim().length >= 12) {
      setIsAnalyzing(true);
      const wardObj = wards.find((w) => w.id === selectedWard);
      const timer = setTimeout(async () => {
        const analysis = await api.previewComplaint(
          complaintText.trim(),
          wardObj?.name_en,
          area.trim() || undefined
        );
        setPreviewAnalysis(analysis);
        setIsAnalyzing(false);
      }, 350);
      return () => clearTimeout(timer);
    } else {
      setPreviewAnalysis(null);
      setIsAnalyzing(false);
    }
  }, [complaintText, selectedWard, area, wards]);

  const handleVoiceTranscribe = (text: string) => {
    if (!text || !text.trim()) return;
    setComplaintText(text.trim());
  };

  const handleQuickChip = (chipText: string) => {
    setComplaintText(chipText);
  };

  const executeSubmission = async () => {
    if (complaintText.trim().length < 10) {
      setErrorMsg(t('err_required_text'));
      return;
    }

    setErrorMsg(null);
    setIsSubmitting(true);

    try {
      const wardObj = wards.find((w) => w.id === selectedWard);
      const wardName = wardObj ? wardObj.name_en : 'Ward 150 - Bellandur';

      const result = await api.submitComplaint({
        complaint_text: complaintText.trim(),
        language: 'kn',
        ward: wardName,
        area: area.trim(),
        address: address.trim() || undefined,
        duration,
      });

      setSubmittedComplaint(result.complaint);
      setIsReviewing(false);
      notify({
        type: 'success',
        title: t('success_title'),
        message: `${t('label_tracking_id')}: ${result.complaint.tracking_id}`,
      });
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : t('err_api_failure');
      setErrorMsg(msg);
      notify({ type: 'error', message: msg });
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    await executeSubmission();
  };

  const handleReviewStep = () => {
    if (complaintText.trim().length < 10) {
      setErrorMsg(t('err_required_text'));
      return;
    }
    setErrorMsg(null);
    setIsReviewing(true);
  };

  const handleCopyId = () => {
    const trId =
      submittedComplaint?.tracking_id ||
      (submittedComplaint?.id
        ? `JD-2026-${submittedComplaint.id.slice(0, 8).toUpperCase()}`
        : '');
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
    setAddress('');
    setPreviewAnalysis(null);
    setErrorMsg(null);
    setIsReviewing(false);
  };

  const quickChips = [
    {
      label: language === 'kn' ? 'ಕುಡಿಯುವ ನೀರಿನ ಸಮಸ್ಯೆ' : 'Drinking Water Leak',
      text: 'ನಮ್ಮ ಬಡಾವಣೆಯಲ್ಲಿ ಕುಡಿಯುವ ನೀರು ಬರುತ್ತಿಲ್ಲ, ಪೈಪ್ ಲೈನ್ ಲೀಕೇಜ್ ಆಗಿದೆ ದಯವಿಟ್ಟು ಸರಿಪಡಿಸಿ.',
    },
    {
      label: language === 'kn' ? 'ರಸ್ತೆ ಗುಂಡಿಗಳು' : 'Road Potholes',
      text: 'ಮುಖ್ಯರಸ್ತೆಯಲ್ಲಿ ಆಳವಾದ ಗುಂಡಿಗಳು ಬಿದ್ದಿದ್ದು ವಾಹನ ಸವಾರರಿಗೆ ಅಪಘಾತದ ಅಪಾಯವಿದೆ.',
    },
    {
      label: language === 'kn' ? 'ಬೀದಿದೀಪ ಕೆಟ್ಟಿದೆ' : 'Street Light Outage',
      text: 'ಬೀದಿದೀಪಗಳು ಕೆಟ್ಟು ಹೋಗಿದ್ದು ರಾತ್ರಿ ವೇಳೆ ಕತ್ತಲೆಯಾಗಿ ಓಡಾಡಲು ಕಷ್ಟವಾಗುತ್ತಿದೆ.',
    },
    {
      label: language === 'kn' ? 'ಕಸ ವಿಲೇವಾರಿ' : 'Garbage Collection',
      text: 'ರಸ್ತೆ ಬದಿಯಲ್ಲಿ ಕಸದ ರಾಶಿ ಬಿದ್ದಿದ್ದು ದುರ್ನಾತ ಬೀರುತ್ತಿದೆ, ಕಸ ವಿಲೇವಾರಿ ವಾಹನ ಬರುತ್ತಿಲ್ಲ.',
    },
  ];

  const selectedWardObj = wards.find((w) => w.id === selectedWard);

  return (
    <div className="page-container container" data-testid="submit-page">
      <PageHeader
        eyebrow={language === 'kn' ? 'ನಾಗರಿಕ ಕುಂದುಕೊರತೆ ದಾಖಲಾತಿ' : 'Citizen Grievance Filing'}
        title={t('submit_title')}
        subtitle={t('submit_subtitle')}
      />

      {submittedComplaint ? (
        <div className="success-card" data-testid="success-card">
          <div className="success-icon-wrap" aria-hidden="true">
            <CheckCircle2 size={44} />
          </div>
          <h3 className="success-heading">{t('success_title')}</h3>
          <p className="success-body">{t('success_msg')}</p>

          <div className="tracking-id-box">
            <span className="tracking-label">{t('label_tracking_id')}</span>
            <div className="tracking-code-group">
              <span className="tracking-code" data-testid="tracking-id-value">
                {submittedComplaint.tracking_id ||
                  (submittedComplaint.id
                    ? `JD-2026-${submittedComplaint.id.slice(0, 8).toUpperCase()}`
                    : 'JD-2026-REGISTERED')}
              </span>
              <button
                type="button"
                className="btn-copy"
                onClick={handleCopyId}
                aria-label="Copy Tracking ID"
                data-testid="copy-id-btn"
              >
                {copied ? <Check size={14} aria-hidden="true" /> : <Copy size={14} aria-hidden="true" />}
                <span>{copied ? t('btn_copied') : t('btn_copy')}</span>
              </button>
            </div>
          </div>

          <div className="submitted-summary-chips">
            <div className="summary-chip">
              <span className="chip-key">{t('ai_department')}:</span>
              <span className="chip-val">{getDepartmentDisplayName(submittedComplaint, language)}</span>
            </div>
            <div className="summary-chip">
              <span className="chip-key">{t('ai_urgency')}:</span>
              <UrgencyBadge urgency={submittedComplaint.urgency} />
            </div>
            <div className="summary-chip">
              <span className="chip-key">{language === 'kn' ? 'ಸ್ಥಿತಿ:' : 'Status:'}</span>
              <GrievanceStatusBadge status={submittedComplaint.status} />
            </div>
            {submittedComplaint.ward && (
              <div className="summary-chip">
                <span className="chip-key">{t('label_ward')}:</span>
                <span className="chip-val">{submittedComplaint.ward}</span>
              </div>
            )}
            {submittedComplaint.created_at && (
              <div className="summary-chip">
                <span className="chip-key">{language === 'kn' ? 'ದಾಖಲಾದ ಸಮಯ:' : 'Submitted:'}</span>
                <span className="chip-val">{formatDateTime(submittedComplaint.created_at, language)}</span>
              </div>
            )}
          </div>

          <div className="success-actions">
            <button
              type="button"
              className="btn btn-primary"
              onClick={() => navigate(`/track?id=${encodeURIComponent(submittedComplaint.tracking_id)}`)}
              data-testid="goto-track-btn"
            >
              <SearchCheck size={17} aria-hidden="true" />
              <span>{t('btn_track_now')}</span>
            </button>
            <button
              type="button"
              className="btn btn-outline"
              onClick={handleReset}
              data-testid="submit-another-btn"
            >
              {t('btn_submit_another')}
            </button>
          </div>
        </div>
      ) : (
        <div className="grid-form-layout">
          <form onSubmit={handleSubmit} className="grievance-form" noValidate>
            {/* Guided Step Indicator */}
            <div className="guided-steps-bar" aria-label="Submission steps">
              <span className={`guided-step-pill ${!isReviewing ? 'active' : 'completed'}`}>
                1. {language === 'kn' ? 'ದೂರು & ಸ್ಥಳ' : 'Input & Location'}
              </span>
              <span className={`guided-step-pill ${previewAnalysis ? 'completed' : ''}`}>
                2. {language === 'kn' ? 'AI ವಿಶ್ಲೇಷಣೆ' : 'AI Preview'}
              </span>
              <span className={`guided-step-pill ${isReviewing ? 'active' : ''}`}>
                3. {language === 'kn' ? 'ದೃಢೀಕರಣ' : 'Confirm & Submit'}
              </span>
            </div>

            {errorMsg && (
              <div className="alert-error form-error-banner" role="alert" data-testid="form-error-msg">
                {errorMsg}
              </div>
            )}

            {isReviewing ? (
              <div className="review-confirmation-panel" data-testid="review-confirmation-panel">
                <h3 className="review-heading">
                  <Sparkles size={18} aria-hidden="true" />
                  <span>{language === 'kn' ? 'ಅಂತಿಮ ಸಲ್ಲಿಕೆ ಪೂರ್ವ ಪರಿಶೀಲನೆ' : 'Final Review Before Submission'}</span>
                </h3>
                <div className="review-block">
                  <span className="review-label">{t('label_complaint_text')}</span>
                  <p className="review-text">{complaintText}</p>
                </div>
                <div className="review-meta-grid">
                  <div>
                    <span className="review-label">{t('label_ward')}</span>
                    <strong>{selectedWardObj ? (language === 'kn' ? selectedWardObj.name_kn : selectedWardObj.name_en) : selectedWard}</strong>
                  </div>
                  <div>
                    <span className="review-label">{t('label_area')}</span>
                    <strong>{area || '—'}</strong>
                  </div>
                </div>
                <div className="form-submit-actions">
                  <button
                    type="button"
                    className="btn btn-outline"
                    onClick={() => setIsReviewing(false)}
                    disabled={isSubmitting}
                  >
                    <Edit3 size={16} aria-hidden="true" />
                    <span>{language === 'kn' ? 'ತಿದ್ದುಪಡಿ ಮಾಡಿ' : 'Edit Details'}</span>
                  </button>
                  <button
                    type="submit"
                    className="btn btn-primary btn-submit-main"
                    disabled={isSubmitting}
                    data-testid="confirm-submit-btn"
                  >
                    <Send size={16} aria-hidden="true" />
                    <span>{isSubmitting ? t('btn_submitting') : t('btn_submit')}</span>
                  </button>
                </div>
              </div>
            ) : (
              <>
                {/* Step 1: Kannada Voice & Text */}
                <div className="form-group voice-group">
                  <label className="form-label">
                    <span>{t('voice_button_start')}</span>
                    <span className="badge-optional">{language === 'kn' ? 'ಧ್ವನಿ ಅಥವಾ ಪಠ್ಯ' : 'Voice or Text'}</span>
                  </label>
                  <VoiceRecorder
                    onTranscribe={handleVoiceTranscribe}
                    onClearRecording={() => setComplaintText('')}
                    disabled={isSubmitting}
                  />
                </div>

                <div className="quick-chips-section">
                  <span className="chips-label">
                    {language === 'kn' ? 'ತ್ವರಿತ ಮಾದರಿಗಳು:' : 'Quick templates:'}
                  </span>
                  <div className="chips-row">
                    {quickChips.map((chip, idx) => (
                      <button
                        key={idx}
                        type="button"
                        className="chip-btn"
                        onClick={() => handleQuickChip(chip.text)}
                      >
                        {chip.label}
                      </button>
                    ))}
                  </div>
                </div>

                <div className="form-group">
                  <label htmlFor="complaint-text" className="form-label">
                    <span>
                      <FileText size={15} aria-hidden="true" /> {t('label_complaint_text')} <span className="req-star">*</span>
                    </span>
                  </label>
                  <textarea
                    id="complaint-text"
                    className="form-textarea"
                    rows={5}
                    value={complaintText}
                    onChange={(e) => setComplaintText(e.target.value)}
                    placeholder={t('placeholder_complaint_text')}
                    required
                    data-testid="complaint-textarea"
                  />
                  <div className="form-help-row">
                    <span className="char-count">
                      {complaintText.length} {language === 'kn' ? 'ಅಕ್ಷರಗಳು' : 'characters'}
                    </span>
                    <span className="ai-hint">
                      {language === 'kn'
                        ? 'AI ನೇರವಾಗಿ ಕನ್ನಡದಲ್ಲೇ ವರ್ಗೀಕರಿಸುತ್ತದೆ'
                        : 'Analyzed directly in Kannada via NLP'}
                    </span>
                  </div>
                </div>

                {/* Step 2: Location Information */}
                {autoDetectedLoc && (
                  <div className="auto-location-pill" data-testid="auto-detected-loc">
                    <MapPin size={14} aria-hidden="true" />
                    <span>
                      {language === 'kn' ? 'ಸ್ವಯಂಚಾಲಿತವಾಗಿ ಗುರುತಿಸಲಾದ ಸ್ಥಳ:' : 'Auto-detected location:'}{' '}
                      <strong>{autoDetectedLoc}</strong>
                    </span>
                  </div>
                )}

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
                      data-testid="ward-select"
                    >
                      {wards.map((w) => (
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
                      id="area-input"
                      type="text"
                      className="form-input"
                      value={area}
                      onChange={(e) => setArea(e.target.value)}
                      placeholder={t('placeholder_area')}
                      data-testid="area-input"
                    />
                  </div>
                </div>

                <div className="form-group">
                  <label htmlFor="address-input" className="form-label">
                    {language === 'kn' ? 'ನಿಖರ ವಿಳಾಸ / ಲ್ಯಾಂಡ್‌ಮಾರ್ಕ್ (ಐಚ್ಛಿಕ)' : 'Street / Landmark Details (Optional)'}
                  </label>
                  <input
                    id="address-input"
                    type="text"
                    className="form-input"
                    value={address}
                    onChange={(e) => setAddress(e.target.value)}
                    placeholder={language === 'kn' ? 'ಉದಾ: 4ನೇ ಕ್ರಾಸ್, ದೇವಸ್ಥಾನದ ಹತ್ತಿರ' : 'e.g., 4th Cross, Near Bus Stop'}
                    data-testid="address-input"
                  />
                </div>

                {/* Step 3: Duration */}
                <div className="form-group">
                  <label className="form-label">{t('label_duration')}</label>
                  <div className="duration-radio-group">
                    {[
                      { val: 'today', label: t('duration_today') },
                      { val: '2_3_days', label: t('duration_2_3_days') },
                      { val: 'week', label: t('duration_week') },
                      { val: 'month', label: t('duration_month') },
                    ].map((opt) => (
                      <label
                        key={opt.val}
                        className={`duration-card ${duration === opt.val ? 'selected' : ''}`}
                      >
                        <input
                          type="radio"
                          name="duration"
                          value={opt.val}
                          checked={duration === opt.val}
                          onChange={() => setDuration(opt.val)}
                        />
                        <span>{opt.label}</span>
                      </label>
                    ))}
                  </div>
                </div>

                <div className="form-submit-actions">
                  <button
                    type="button"
                    className="btn btn-outline"
                    onClick={handleReset}
                    disabled={isSubmitting}
                  >
                    {t('btn_clear')}
                  </button>
                  <button
                    type="button"
                    className="btn btn-outline"
                    onClick={handleReviewStep}
                    disabled={isSubmitting}
                    data-testid="review-step-btn"
                  >
                    {language === 'kn' ? 'ಪರಿಶೀಲಿಸಿ' : 'Review Summary'}
                  </button>
                  <button
                    type="submit"
                    className="btn btn-primary btn-submit-main"
                    disabled={isSubmitting}
                    data-testid="submit-btn"
                  >
                    {isSubmitting ? t('btn_submitting') : t('btn_submit')}
                  </button>
                </div>
              </>
            )}
          </form>

          <aside className="ai-sidebar-panel">
            <div className="sidebar-info-card">
              <h4 className="sidebar-title">{t('ai_preview_title')}</h4>
              <p className="sidebar-subtitle">
                {language === 'kn'
                  ? 'ನೀವು ಟೈಪ್ ಮಾಡಿದಂತೆ AI ಇಲಾಖೆ, ವರ್ಗ ಮತ್ತು ತುರ್ತು ಮಟ್ಟವನ್ನು ಅಂದಾಜಿಸುತ್ತದೆ.'
                  : 'Live backend Kannada NLP classification of civic department, category, and urgency.'}
              </p>

              {!previewAnalysis && !isAnalyzing ? (
                <div className="ai-empty-state">
                  <p>
                    {language === 'kn'
                      ? 'ದೂರಿನ ವಿವರಣೆಯನ್ನು ನಮೂದಿಸಲು ಪ್ರಾರಂಭಿಸಿ (ಕನಿಷ್ಠ 12 ಅಕ್ಷರಗಳು)...'
                      : 'Start typing your complaint in Kannada (min 12 chars) for live AI triage preview...'}
                  </p>
                </div>
              ) : (
                <AIPreviewCard analysis={previewAnalysis} isLoading={isAnalyzing} />
              )}
            </div>

            <div className="security-guarantee-card">
              <h4 className="guarantee-title">
                {language === 'kn' ? 'ಭದ್ರತೆ ಮತ್ತು ಪಾರದರ್ಶಕತೆ' : 'Privacy & Accountability'}
              </h4>
              <ul className="guarantee-list">
                <li>
                  {language === 'kn'
                    ? 'ಪ್ರತಿಯೊಂದು ದೂರಿಗೂ ವಿಶಿಷ್ಟ ಟ್ರ್ಯಾಕಿಂಗ್ ಐಡಿ ನೀಡಲಾಗುತ್ತದೆ.'
                    : 'Every grievance receives a verifiable tracking ID.'}
                </li>
                <li>
                  {language === 'kn'
                    ? 'ನಿಮ್ಮ ಮೂಲ ಕನ್ನಡ ಪಠ್ಯವನ್ನು ಬದಲಾಯಿಸಲಾಗುವುದಿಲ್ಲ.'
                    : 'Your original Kannada complaint text is preserved verbatim.'}
                </li>
              </ul>
            </div>
          </aside>
        </div>
      )}
    </div>
  );
};
