import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { useLanguage } from '../i18n/LanguageContext';

export const Header: React.FC = () => {
  const { language, toggleLanguage, t } = useLanguage();
  const location = useLocation();

  return (
    <header className="civic-header">
      <div className="civic-header-top">
        <div className="container header-container">
          <div className="brand-group">
            <Link to="/" className="brand-link" aria-label="Janadhwani Home">
              <div className="emblem-container">
                {/* Karnataka Gandaberunda / Civic emblem representation */}
                <div className="civic-seal">
                  <span className="seal-char">ಜನ</span>
                </div>
              </div>
              <div className="brand-titles">
                <h1 className="brand-name">{t('app_name')}</h1>
                <p className="brand-tagline">{t('app_tagline')}</p>
              </div>
            </Link>
          </div>

          <div className="header-actions">
            <button
              type="button"
              className="lang-switcher-btn"
              onClick={toggleLanguage}
              aria-label={`Switch language to ${language === 'kn' ? 'English' : 'Kannada'}`}
              data-testid="language-toggle-btn"
            >
              <span className="lang-icon">🌐</span>
              <span className="lang-text">{t('switch_language')}</span>
            </button>
          </div>
        </div>
      </div>

      <nav className="civic-nav" aria-label="Main Navigation">
        <div className="container nav-container">
          <ul className="nav-links">
            <li>
              <Link
                to="/"
                className={`nav-link ${location.pathname === '/' ? 'active' : ''}`}
                data-testid="nav-home-link"
              >
                🏠 {t('nav_home')}
              </Link>
            </li>
            <li>
              <Link
                to="/submit"
                className={`nav-link ${location.pathname === '/submit' ? 'active' : ''}`}
                data-testid="nav-submit-link"
              >
                📝 {t('nav_submit')}
              </Link>
            </li>
            <li>
              <Link
                to="/track"
                className={`nav-link ${location.pathname.startsWith('/track') ? 'active' : ''}`}
                data-testid="nav-track-link"
              >
                🔍 {t('nav_track')}
              </Link>
            </li>
            <li>
              <Link
                to="/admin"
                className={`nav-link ${location.pathname.startsWith('/admin') ? 'active' : ''}`}
                data-testid="nav-admin-link"
              >
                🏛️ {t('nav_admin')}
              </Link>
            </li>
          </ul>
          <div className="portal-badge">
            <span className="portal-status-dot"></span>
            <span>AI Triage Active</span>
          </div>
        </div>
      </nav>
    </header>
  );
};
