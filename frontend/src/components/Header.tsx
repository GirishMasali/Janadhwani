import React, { useState, useEffect } from 'react';
import { Link, useLocation } from 'react-router-dom';
import {
  Landmark,
  Globe,
  Home,
  FilePlus2,
  SearchCheck,
  ShieldCheck,
  UserCheck,
  Menu,
  X,
  Type,
  Contrast,
} from 'lucide-react';
import { useLanguage } from '../i18n/LanguageContext';

export const Header: React.FC = () => {
  const { language, toggleLanguage, t } = useLanguage();
  const location = useLocation();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [largeText, setLargeText] = useState(false);
  const [highContrast, setHighContrast] = useState(false);

  useEffect(() => {
    document.documentElement.dataset.textScale = largeText ? 'large' : 'normal';
  }, [largeText]);

  useEffect(() => {
    document.documentElement.dataset.contrast = highContrast ? 'high' : 'normal';
  }, [highContrast]);

  useEffect(() => {
    setMobileMenuOpen(false);
  }, [location.pathname]);

  return (
    <header className="civic-header">
      <a href="#main-content" className="skip-link">
        {t('skip_to_content')}
      </a>

      {/* Top Accessibility & Portal Identification Bar */}
      <div className="gov-utility-bar">
        <div className="container gov-utility-inner">
          <div className="gov-portal-id">
            <Landmark size={14} aria-hidden="true" />
            <span>{t('gov_portal_banner')}</span>
          </div>
          <div className="gov-a11y-controls">
            <button
              type="button"
              className={`a11y-btn ${largeText ? 'active' : ''}`}
              onClick={() => setLargeText((prev) => !prev)}
              aria-pressed={largeText}
              title={t('a11y_text_size')}
              data-testid="a11y-text-size-btn"
            >
              <Type size={13} aria-hidden="true" />
              <span>{largeText ? 'A-' : 'A+'}</span>
            </button>
            <button
              type="button"
              className={`a11y-btn ${highContrast ? 'active' : ''}`}
              onClick={() => setHighContrast((prev) => !prev)}
              aria-pressed={highContrast}
              title={t('a11y_high_contrast')}
              data-testid="a11y-contrast-btn"
            >
              <Contrast size={13} aria-hidden="true" />
              <span className="a11y-btn-label">{t('a11y_high_contrast')}</span>
            </button>
          </div>
        </div>
      </div>

      {/* Main Brand Header */}
      <div className="civic-header-top">
        <div className="container header-container">
          <div className="brand-group">
            <Link to="/" className="brand-link" aria-label="Janadhwani Home">
              <div className="civic-seal" aria-hidden="true">
                <span className="seal-char">ಜನ</span>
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
              <Globe size={16} aria-hidden="true" />
              <span className="lang-text">{t('switch_language')}</span>
            </button>

            <button
              type="button"
              className="nav-toggle-btn"
              onClick={() => setMobileMenuOpen((prev) => !prev)}
              aria-expanded={mobileMenuOpen}
              aria-label={t('nav_menu_toggle')}
              data-testid="mobile-nav-toggle-btn"
            >
              {mobileMenuOpen ? <X size={20} aria-hidden="true" /> : <Menu size={20} aria-hidden="true" />}
            </button>
          </div>
        </div>
      </div>

      {/* Primary Navigation Bar */}
      <nav className="civic-nav" aria-label="Main Navigation">
        <div className="container nav-container">
          <ul className={`nav-links ${mobileMenuOpen ? 'open' : ''}`}>
            <li>
              <Link
                to="/"
                className={`nav-link ${location.pathname === '/' ? 'active' : ''}`}
                data-testid="nav-home-link"
              >
                <Home size={16} aria-hidden="true" />
                <span>{t('nav_home')}</span>
              </Link>
            </li>
            <li>
              <Link
                to="/submit"
                className={`nav-link ${location.pathname === '/submit' ? 'active' : ''}`}
                data-testid="nav-submit-link"
              >
                <FilePlus2 size={16} aria-hidden="true" />
                <span>{t('nav_submit')}</span>
              </Link>
            </li>
            <li>
              <Link
                to="/track"
                className={`nav-link ${location.pathname.startsWith('/track') ? 'active' : ''}`}
                data-testid="nav-track-link"
              >
                <SearchCheck size={16} aria-hidden="true" />
                <span>{t('nav_track')}</span>
              </Link>
            </li>
            <li>
              <Link
                to="/citizen/dashboard"
                className={`nav-link ${location.pathname.startsWith('/citizen') ? 'active' : ''}`}
                data-testid="nav-citizen-link"
              >
                <UserCheck size={16} aria-hidden="true" />
                <span>{language === 'kn' ? 'ನನ್ನ ಖಾತೆ' : 'My Portal'}</span>
              </Link>
            </li>
            <li>
              <Link
                to="/admin"
                className={`nav-link ${location.pathname.startsWith('/admin') || location.pathname === '/login' ? 'active' : ''}`}
                data-testid="nav-admin-link"
              >
                <ShieldCheck size={16} aria-hidden="true" />
                <span>{t('nav_admin')}</span>
              </Link>
            </li>
          </ul>
          <div className="portal-badge">
            <span className="portal-status-dot" aria-hidden="true"></span>
            <span>{language === 'kn' ? 'AI ವರ್ಗೀಕರಣ ಸಕ್ರಿಯ' : 'AI Triage Active'}</span>
          </div>
        </div>
      </nav>
    </header>
  );
};
