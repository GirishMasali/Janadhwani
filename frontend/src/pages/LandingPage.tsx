import React from 'react';
import { useNavigate } from 'react-router-dom';
import {
  FilePlus2,
  SearchCheck,
  ShieldCheck,
  UserCheck,
  Mic,
  Cpu,
  Building2,
  CheckCircle2,
  Droplets,
  Route,
  Zap,
  Trash2,
  Bus,
  Lightbulb,
  HelpCircle,
  PhoneCall,
  ArrowRight,
  GitBranch,
} from 'lucide-react';
import { useLanguage } from '../i18n/LanguageContext';

export const LandingPage: React.FC = () => {
  const { language } = useLanguage();
  const navigate = useNavigate();

  const serviceSteps = [
    {
      icon: <Mic size={22} />,
      title_kn: '೧. ಕನ್ನಡದಲ್ಲಿ ದೂರು ಸಲ್ಲಿಸಿ',
      title_en: '1. Submit in Kannada',
      desc_kn: 'ಧ್ವನಿ ಅಥವಾ ಪಠ್ಯದ ಮೂಲಕ ನಿಮ್ಮ ವಾರ್ಡ್ ಸಮಸ್ಯೆಯನ್ನು ದಾಖಲಿಸಿ.',
      desc_en: 'Speak or type your civic grievance in Kannada with ward details.',
    },
    {
      icon: <Cpu size={22} />,
      title_kn: '೨. ಸ್ವಯಂಚಾಲಿತ AI ವಿಶ್ಲೇಷಣೆ',
      title_en: '2. AI Triage & Urgency',
      desc_kn: 'ನೈಸರ್ಗಿಕ ಭಾಷಾ ಸಂಸ್ಕರಣೆ ಇಲಾಖೆ, ವರ್ಗ ಮತ್ತು ತುರ್ತು ಮಟ್ಟವನ್ನು ಗುರುತಿಸುತ್ತದೆ.',
      desc_en: 'Kannada NLP identifies department, category, and priority level.',
    },
    {
      icon: <Building2 size={22} />,
      title_kn: '೩. ಸಂಬಂಧಪಟ್ಟ ಇಲಾಖೆಗೆ ರವಾನೆ',
      title_en: '3. Department Routing',
      desc_kn: 'ಅಧಿಕೃತ ವಾರ್ಡ್ ನೋಡಲ್ ಅಧಿಕಾರಿಗಳಿಗೆ ತಕ್ಷಣವೇ ದೂರು ತಲುಪುತ್ತದೆ.',
      desc_en: 'Grievance is routed directly to the responsible municipal ward officer.',
    },
    {
      icon: <CheckCircle2 size={22} />,
      title_kn: '೪. ಟ್ರ್ಯಾಕಿಂಗ್ ಮತ್ತು ಪ್ರತಿಕ್ರಿಯೆ',
      title_en: '4. Track & Rate Resolution',
      desc_kn: 'ಟ್ರ್ಯಾಕಿಂಗ್ ಸಂಖ್ಯೆ ಮೂಲಕ ಪ್ರತಿ ಹಂತದ ಸ್ಥಿತಿಯನ್ನು ಪರಿಶೀಲಿಸಿ.',
      desc_en: 'Follow live timeline updates and submit satisfaction feedback.',
    },
  ];

  const categories = [
    { icon: <Droplets size={20} />, kn: 'ಕುಡಿಯುವ ನೀರು (BWSSB)', en: 'Water Supply' },
    { icon: <Route size={20} />, kn: 'ರಸ್ತೆ ಮತ್ತು ಮೂಲಸೌಕರ್ಯ', en: 'Roads & Infrastructure' },
    { icon: <Zap size={20} />, kn: 'ವಿದ್ಯುತ್ ಸರಬರಾಜು (BESCOM)', en: 'Electricity' },
    { icon: <Trash2 size={20} />, kn: 'ನೈರ್ಮಲ್ಯ ಮತ್ತು ಕಸ ನಿರ್ವಹಣೆ', en: 'Sanitation & Waste' },
    { icon: <Bus size={20} />, kn: 'ಸಾರ್ವಜನಿಕ ಸಾರಿಗೆ (BMTC)', en: 'Public Transport' },
    { icon: <Lightbulb size={20} />, kn: 'ಬೀದಿದೀಪ ನಿರ್ವಹಣೆ', en: 'Street Lighting' },
    { icon: <HelpCircle size={20} />, kn: 'ಇತರ ನಾಗರಿಕ ಸಮಸ್ಯೆಗಳು', en: 'Other Civic Matters' },
  ];

  return (
    <div className="landing-page-container container" data-testid="landing-page">
      {/* Hero Section */}
      <section className="gov-hero-card">
        <div className="gov-hero-content">
          <div className="landing-badge">
            {language === 'kn'
              ? 'ಕರ್ನಾಟಕ ಸಾರ್ವಜನಿಕ ಕುಂದುಕೊರತೆ ಬುದ್ಧಿವಂತ ವೇದಿಕೆ'
              : 'Karnataka Public Grievance Intelligence Portal'}
          </div>
          <h1 className="landing-title">
            {language === 'kn' ? 'ಜನಧ್ವನಿಗೆ ಸುಸ್ವಾಗತ' : 'Welcome to Janadhwani'}
          </h1>
          <p className="hero-motto">
            {language === 'kn'
              ? 'ನಿಮ್ಮ ಧ್ವನಿ. ನಿಮ್ಮ ವಾರ್ಡ್. ನಿಮ್ಮ ಪರಿಹಾರ.'
              : 'Your Voice. Your Ward. Your Solution.'}
          </p>
          <p className="landing-tagline">
            {language === 'kn'
              ? 'ಕನ್ನಡ ಧ್ವನಿ ಮತ್ತು ಪಠ್ಯದ ಮೂಲಕ ಸಾರ್ವಜನಿಕ ಕುಂದುಕೊರತೆಗಳನ್ನು ದಾಖಲಿಸಿ. ನಮ್ಮ AI ವ್ಯವಸ್ಥೆ ಸ್ವಯಂಚಾಲಿತವಾಗಿ ಇಲಾಖೆಯನ್ನು ಗುರುತಿಸಿ ವಾರ್ಡ್ ಅಧಿಕಾರಿಗಳಿಗೆ ರವಾನಿಸುತ್ತದೆ.'
              : 'Submit civic issues in Kannada via voice or text. Our AI pipeline classifies the department, urgency, and duplicates to route grievances transparently to municipal officers.'}
          </p>
          <div className="hero-cta-row">
            <button
              type="button"
              className="btn btn-saffron"
              onClick={() => navigate('/submit')}
              data-testid="enter-citizen-btn"
            >
              <FilePlus2 size={18} aria-hidden="true" />
              <span>{language === 'kn' ? 'ಹೊಸ ದೂರು ದಾಖಲಿಸಿ' : 'Submit Grievance'}</span>
            </button>
            <button
              type="button"
              className="btn btn-hero-outline"
              onClick={() => navigate('/track')}
              data-testid="track-citizen-btn"
            >
              <SearchCheck size={18} aria-hidden="true" />
              <span>{language === 'kn' ? 'ದೂರು ಸ್ಥಿತಿ ಪರಿಶೀಲಿಸಿ' : 'Track Grievance'}</span>
            </button>
            <button
              type="button"
              className="btn btn-hero-outline"
              onClick={() => navigate('/citizen/auth')}
              data-testid="citizen-portal-auth-btn"
            >
              <UserCheck size={18} aria-hidden="true" />
              <span>{language === 'kn' ? 'ನಾಗರಿಕ ಲಾಗಿನ್' : 'Citizen Portal'}</span>
            </button>
          </div>
        </div>
      </section>

      {/* Role Entry Cards */}
      <section className="role-selection-grid" aria-label="Portal Access">
        <div className="role-card role-citizen-card" data-testid="card-citizen">
          <div className="role-badge citizen-badge">
            {language === 'kn' ? 'ನಾಗರಿಕ ವೇದಿಕೆ' : 'Citizen Portal'}
          </div>
          <h2 className="role-heading">
            {language === 'kn' ? 'ನಾನು ಒಬ್ಬ ನಾಗರಿಕ' : 'I am a Citizen'}
          </h2>
          <p className="role-description">
            {language === 'kn'
              ? 'ನಿಮ್ಮ ಬಡಾವಣೆಯ ರಸ್ತೆ, ನೀರು, ವಿದ್ಯುತ್ ಅಥವಾ ನೈರ್ಮಲ್ಯ ಸಮಸ್ಯೆಗಳನ್ನು ಕನ್ನಡದಲ್ಲಿ ದಾಖಲಿಸಿ ಮತ್ತು ಟ್ರ್ಯಾಕಿಂಗ್ ID ಮೂಲಕ ಪರಿಶೀಲಿಸಿ.'
              : 'Register neighborhood civic grievances in Kannada, view AI routing predictions, track live timelines, and rate completed resolutions.'}
          </p>
          <div className="role-actions">
            <button
              type="button"
              className="btn btn-primary role-btn"
              onClick={() => navigate('/submit')}
            >
              <span>{language === 'kn' ? 'ದೂರು ದಾಖಲಾತಿ ಪ್ರಾರಂಭಿಸಿ' : 'Start Grievance Submission'}</span>
              <ArrowRight size={17} aria-hidden="true" />
            </button>
            <button
              type="button"
              className="btn btn-outline role-btn-outline"
              onClick={() => navigate('/citizen/dashboard')}
            >
              <span>{language === 'kn' ? 'ನನ್ನ ದೂರುಗಳ ಡ್ಯಾಶ್‌ಬೋರ್ಡ್' : 'My Citizen Dashboard'}</span>
            </button>
          </div>
        </div>

        <div className="role-card role-official-card" data-testid="card-official">
          <div className="role-badge official-badge">
            {language === 'kn' ? 'ಸರ್ಕಾರಿ ಅಧಿಕಾರಿಗಳು & ವಾರ್ಡ್ ಕಚೇರಿ' : 'Govt Officers & Ward Office'}
          </div>
          <h2 className="role-heading">
            {language === 'kn' ? 'ನಾನು ಒಬ್ಬ ಸರ್ಕಾರಿ ಅಧಿಕಾರಿ' : 'I am a Govt Officer'}
          </h2>
          <p className="role-description">
            {language === 'kn'
              ? 'ವಾರ್ಡ್ ಮಟ್ಟದ ದೂರುಗಳ ನಿರ್ವಹಣೆ, ಪುನರಾವರ್ತಿತ ಕ್ಲಸ್ಟರ್‌ಗಳ ಪತ್ತೆ, ಹಾಟ್‌ಸ್ಪಾಟ್ ವಿಶ್ಲೇಷಣೆ ಮತ್ತು ಅಧಿಕೃತ ಪರಿಹಾರ ದಾಖಲಾತಿ.'
              : 'Access the Ward Nodal Officer workspace for department triage, duplicate cluster review, ward hotspots, escalations, and audit-logged updates.'}
          </p>
          <div className="role-actions">
            <button
              type="button"
              className="btn btn-official role-btn"
              onClick={() => navigate('/admin')}
              data-testid="enter-official-btn"
            >
              <ShieldCheck size={18} aria-hidden="true" />
              <span>{language === 'kn' ? 'ವಾರ್ಡ್ ಕಚೇರಿ ಪ್ರವೇಶಿಸಿ' : 'Enter Ward Office Portal'}</span>
            </button>
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section className="landing-section">
        <div className="landing-section-header">
          <h2>{language === 'kn' ? 'ದೂರು ಪರಿಹಾರ ಪ್ರಕ್ರಿಯೆ ಹೇಗೆ ಕಾರ್ಯನಿರ್ವಹಿಸುತ್ತದೆ' : 'How Janadhwani Works'}</h2>
          <p>
            {language === 'kn'
              ? 'ನಾಗರಿಕರಿಂದ ಅಧಿಕಾರಿಗಳವರೆಗೆ ನಾಲ್ಕು ಪಾರದರ್ಶಕ ಹಂತಗಳು'
              : 'Four transparent stages from citizen submission to verified municipal closure'}
          </p>
        </div>
        <div className="workflow-steps-grid">
          {serviceSteps.map((step, i) => (
            <div key={i} className="workflow-step-card">
              <div className="workflow-step-icon" aria-hidden="true">{step.icon}</div>
              <h3>{language === 'kn' ? step.title_kn : step.title_en}</h3>
              <p>{language === 'kn' ? step.desc_kn : step.desc_en}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Key Service Categories */}
      <section className="landing-section">
        <div className="landing-section-header">
          <h2>{language === 'kn' ? 'ಪ್ರಮುಖ ನಾಗರಿಕ ಸೇವಾ ವಿಭಾಗಗಳು' : 'Key Civic Service Categories'}</h2>
        </div>
        <div className="categories-pill-grid">
          {categories.map((cat, idx) => (
            <button
              key={idx}
              type="button"
              className="category-service-card"
              onClick={() => navigate('/submit')}
            >
              <span className="category-service-icon" aria-hidden="true">{cat.icon}</span>
              <span className="category-service-name">{language === 'kn' ? cat.kn : cat.en}</span>
            </button>
          ))}
        </div>
      </section>

      {/* Transparency & Helplines */}
      <section className="landing-transparency-grid">
        <div className="transparency-card">
          <div className="transparency-header">
            <GitBranch size={20} aria-hidden="true" />
            <h3>{language === 'kn' ? 'ಪಾರದರ್ಶಕತೆ ಮತ್ತು ಟ್ರ್ಯಾಕಿಂಗ್' : 'Transparency & Lifecycle Accountability'}</h3>
          </div>
          <p>
            {language === 'kn'
              ? 'ಪ್ರತಿ ದೂರಿಗೆ ವಿಶಿಷ್ಟ ಟ್ರ್ಯಾಕಿಂಗ್ ID (JD-2026-...) ನೀಡಲಾಗುತ್ತದೆ. AI ವರ್ಗೀಕರಣ, ಇಲಾಖಾ ಹಂಚಿಕೆ ಮತ್ತು ಅಧಿಕಾರಿಗಳ ಪ್ರತಿಯೊಂದು ಕ್ರಮವನ್ನು ಆಡಿಟ್ ಇತಿಹಾಸದಲ್ಲಿ ದಾಖಲಿಸಲಾಗುತ್ತದೆ.'
              : 'Every registered complaint receives a unique Tracking ID (JD-2026-...). Department routing, status transitions, and officer remarks are timestamped in an auditable lifecycle.'}
          </p>
        </div>

        <div className="helplines-card">
          <div className="transparency-header">
            <PhoneCall size={20} aria-hidden="true" />
            <h3>{language === 'kn' ? 'ಪ್ರಮುಖ ತುರ್ತು ಸಹಾಯವಾಣಿಗಳು' : 'Important Civic Helplines'}</h3>
          </div>
          <div className="helpline-chips-grid">
            <div className="helpline-chip"><strong>BBMP</strong><span>1533</span></div>
            <div className="helpline-chip"><strong>BESCOM</strong><span>1912</span></div>
            <div className="helpline-chip"><strong>BWSSB</strong><span>1916</span></div>
            <div className="helpline-chip"><strong>Emergency</strong><span>112</span></div>
          </div>
        </div>
      </section>
    </div>
  );
};
