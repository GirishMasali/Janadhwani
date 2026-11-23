import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useLanguage } from '../i18n/LanguageContext';

export const LandingPage: React.FC = () => {
  const { language } = useLanguage();
  const navigate = useNavigate();

  return (
    <div className="landing-page-container" data-testid="landing-page">
      {/* Hero Welcome Header */}
      <section className="landing-hero">
        <div className="landing-badge">
          🏛️ {language === 'kn' ? 'ಕರ್ನಾಟಕ ಸರ್ಕಾರ • ಸಾರ್ವಜನಿಕ ಕುಂದುಕೊರತೆ ವೇದಿಕೆ' : 'Government of Karnataka • Public Grievance Portal'}
        </div>
        <h1 className="landing-title">
          {language === 'kn' ? 'ಜನಧ್ವನಿಗೆ ಸುಸ್ವಾಗತ' : 'Welcome to Janadhwani'}
        </h1>
        <p className="landing-tagline">
          {language === 'kn'
            ? 'ಕನ್ನಡದ ಧ್ವನಿ, ಸರ್ಕಾರದ ತ್ವರಿತ ಸ್ಪಂದನೆ — AI ಆಧಾರಿತ ಕುಂದುಕೊರತೆ ನಿರ್ವಹಣಾ ವ್ಯವಸ್ಥೆ'
            : 'AI-Powered Public Grievance Intelligence & Rapid Municipal Response System'}
        </p>
        <p className="landing-instruction">
          {language === 'kn'
            ? 'ಮುಂದುವರಿಯಲು ದಯವಿಟ್ಟು ನಿಮ್ಮ ಪಾತ್ರವನ್ನು ಆಯ್ಕೆಮಾಡಿ:'
            : 'Please select your role to proceed to your dedicated portal:'}
        </p>
      </section>

      {/* Role Selection Cards Grid */}
      <section className="role-selection-grid" aria-label="Portal Selection">
        {/* Card 1: Citizen Portal */}
        <div className="role-card role-citizen-card" data-testid="card-citizen">
          <div className="role-badge citizen-badge">
            👤 {language === 'kn' ? 'ನಾಗರಿಕ ವೇದಿಕೆ' : 'Citizen Portal'}
          </div>

          <div className="role-icon-wrap">
            <span className="role-emoji">🗣️</span>
          </div>

          <h2 className="role-heading">
            {language === 'kn' ? 'ನಾನು ಒಬ್ಬ ನಾಗರಿಕ' : 'I am a Citizen'}
          </h2>
          <p className="role-description">
            {language === 'kn'
              ? 'ನಿಮ್ಮ ಬಡಾವಣೆಯ ರಸ್ತೆ, ನೀರು, ವಿದ್ಯುತ್ ಅಥವಾ ಇತರ ಸಾರ್ವಜನಿಕ ಸಮಸ್ಯೆಗಳನ್ನು ಕನ್ನಡದಲ್ಲಿ ಧ್ವನಿ ಅಥವಾ ಪಠ್ಯದ ಮೂಲಕ ದಾಖಲಿಸಿ ಮತ್ತು ಪರಿಶೀಲಿಸಿ.'
              : 'Register civic grievances in Kannada using Voice or Text, receive real-time SMS updates, and track progress until full resolution.'}
          </p>

          <div className="role-features-list">
            <div className="role-feature-item">
              <span className="feature-icon">🎙️</span>
              <span>{language === 'kn' ? 'ಕನ್ನಡ ಧ್ವನಿ ಮೂಲಕ ದೂರು ದಾಖಲಾತಿ' : 'Voice Grievance Recording in Kannada'}</span>
            </div>
            <div className="role-feature-item">
              <span className="feature-icon">⚡</span>
              <span>{language === 'kn' ? 'ಸ್ವಯಂಚಾಲಿತ AI ಇಲಾಖಾ ವರ್ಗೀಕರಣ' : 'Automated AI Triage & Department Routing'}</span>
            </div>
            <div className="role-feature-item">
              <span className="feature-icon">🔍</span>
              <span>{language === 'kn' ? 'ಟ್ರ್ಯಾಕಿಂಗ್ ಸಂಖ್ಯೆ ಮೂಲಕ ಲೈವ್ ಸ್ಥಿತಿ' : 'Real-time Tracking via Grievance ID'}</span>
            </div>
          </div>

          <div className="role-actions">
            <button
              type="button"
              className="btn btn-primary role-btn"
              onClick={() => navigate('/submit')}
              data-testid="enter-citizen-btn"
            >
              📝 {language === 'kn' ? 'ಹೊಸ ದೂರು ದಾಖಲಿಸಿ →' : 'Register Grievance →'}
            </button>
            <button
              type="button"
              className="btn btn-outline role-btn-outline"
              onClick={() => navigate('/track')}
              data-testid="track-citizen-btn"
            >
              🔍 {language === 'kn' ? 'ದೂರು ಸ್ಥಿತಿ ಪರಿಶೀಲಿಸಿ' : 'Track Existing Grievance'}
            </button>
          </div>
        </div>

        {/* Card 2: Government Officer & Ward Office */}
        <div className="role-card role-official-card" data-testid="card-official">
          <div className="role-badge official-badge">
            🏛️ {language === 'kn' ? 'ಸರ್ಕಾರಿ ಅಧಿಕಾರಿಗಳು & ವಾರ್ಡ್ ಕಚೇರಿ' : 'Govt Officers & Ward Office'}
          </div>

          <div className="role-icon-wrap official-icon-wrap">
            <span className="role-emoji">🏢</span>
          </div>

          <h2 className="role-heading">
            {language === 'kn' ? 'ನಾನು ಒಬ್ಬ ಸರ್ಕಾರಿ ಅಧಿಕಾರಿ' : 'I am a Govt Officer'}
          </h2>
          <p className="role-description">
            {language === 'kn'
              ? 'ವಾರ್ಡ್ ಮಟ್ಟದ ಸಾರ್ವಜನಿಕ ದೂರುಗಳ ಪರಿಶೀಲನೆ, ನಕಲಿ ಕ್ಲಸ್ಟರ್‌ಗಳ ಪತ್ತೆ, ತುರ್ತು ಆದ್ಯತೆ ನಿಗದಿ ಮತ್ತು ಪರಿಹಾರ ಕ್ರಮಗಳ ದಾಖಲಾತಿ.'
              : 'Ward-level grievance management console, semantic duplicate issue clustering, department-wise triage, and municipal resolution logging.'}
          </p>

          <div className="role-features-list">
            <div className="role-feature-item">
              <span className="feature-icon">📊</span>
              <span>{language === 'kn' ? 'ವಾರ್ಡ್ ಕಚೇರಿ & ದಿನವಾರು ದೂರುಗಳ ಡ್ಯಾಶ್‌ಬೋರ್ಡ್' : 'Ward Office Daily Inflow & Severity Dashboard'}</span>
            </div>
            <div className="role-feature-item">
              <span className="feature-icon">🔗</span>
              <span>{language === 'kn' ? 'ಪುನರಾವರ್ತಿತ ಕ್ಲಸ್ಟರ್‌ಗಳು ಮತ್ತು ಹಾಟ್‌ಸ್ಪಾಟ್‌ಗಳು' : 'Recurring Problem Clusters & Ward Hotspots'}</span>
            </div>
            <div className="role-feature-item">
              <span className="feature-icon">✅</span>
              <span>{language === 'kn' ? 'ಅಧಿಕೃತ ಪರಿಹಾರ ಕ್ರಮ ಮತ್ತು ಸ್ಥಿತಿ ನವೀಕರಣ' : 'Official Action Logging & Status Updates'}</span>
            </div>
          </div>

          <div className="role-actions">
            <button
              type="button"
              className="btn btn-official role-btn"
              onClick={() => navigate('/admin')}
              data-testid="enter-official-btn"
            >
              🏛️ {language === 'kn' ? 'ವಾರ್ಡ್ ಕಚೇರಿ ಪ್ರವೇಶಿಸಿ →' : 'Enter Ward Office Portal →'}
            </button>
          </div>
        </div>
      </section>

      {/* Civic Highlights / Info Strip */}
      <section className="landing-info-strip">
        <div className="info-stat-card">
          <span className="stat-emoji">🤖</span>
          <div className="stat-text">
            <strong>{language === 'kn' ? 'ಕನ್ನಡ AI ತಂತ್ರಜ್ಞಾನ' : '100% Kannada NLP'}</strong>
            <p>{language === 'kn' ? 'ನೇರ ಧ್ವನಿ ಮತ್ತು ಪಠ್ಯ ಸಂಸ್ಕರಣೆ' : 'Direct Speech & Text Classification'}</p>
          </div>
        </div>
        <div className="info-stat-card">
          <span className="stat-emoji">🛡️</span>
          <div className="stat-text">
            <strong>{language === 'kn' ? 'ಸುರಕ್ಷಿತ & ಪಾರದರ್ಶಕ' : 'Privacy & Security'}</strong>
            <p>{language === 'kn' ? 'ನಾಗರಿಕರ ವೈಯಕ್ತಿಕ ವಿವರಗಳ ರಕ್ಷಣೆ' : 'Citizen credentials protected'}</p>
          </div>
        </div>
        <div className="info-stat-card">
          <span className="stat-emoji">📞</span>
          <div className="stat-text">
            <strong>{language === 'kn' ? 'ಮುನ್ಸಿಪಲ್ ಹೆಲ್ಪ್‌ಲೈನ್ಸ್' : 'Civic Helplines'}</strong>
            <p>BBMP: 1533 • BESCOM: 1912 • BWSSB: 1916</p>
          </div>
        </div>
      </section>
    </div>
  );
};
