import React from 'react';
import { Link } from 'react-router-dom';
import { PhoneCall, ShieldCheck } from 'lucide-react';
import { useLanguage } from '../i18n/LanguageContext';

export const Footer: React.FC = () => {
  const { t } = useLanguage();

  return (
    <footer className="civic-footer" role="contentinfo">
      <div className="container footer-content footer-content-4">
        <div className="footer-col">
          <h3 className="footer-heading">{t('footer_about_title')}</h3>
          <p className="footer-text">{t('footer_about_text')}</p>
        </div>

        <div className="footer-col">
          <h3 className="footer-heading">{t('footer_links_title')}</h3>
          <ul className="footer-nav-list">
            <li>
              <Link to="/">{t('nav_home')}</Link>
            </li>
            <li>
              <Link to="/submit">{t('nav_submit')}</Link>
            </li>
            <li>
              <Link to="/track">{t('nav_track')}</Link>
            </li>
            <li>
              <Link to="/login">{t('nav_admin')}</Link>
            </li>
          </ul>
        </div>

        <div className="footer-col">
          <h3 className="footer-heading">
            <PhoneCall size={15} aria-hidden="true" />
            <span>{t('footer_helplines_title')}</span>
          </h3>
          <ul className="helpline-list">
            <li><strong>BBMP:</strong> 1533</li>
            <li><strong>BESCOM:</strong> 1912</li>
            <li><strong>BWSSB:</strong> 1916</li>
            <li><strong>Emergency:</strong> 112</li>
          </ul>
        </div>

        <div className="footer-col">
          <h3 className="footer-heading">
            <ShieldCheck size={15} aria-hidden="true" />
            <span>{t('footer_policies_title')}</span>
          </h3>
          <p className="footer-subtext">{t('footer_privacy_text')}</p>
          <p className="footer-subtext footer-a11y-note">{t('footer_accessibility_note')}</p>
        </div>
      </div>

      <div className="footer-bottom">
        <div className="container footer-bottom-container">
          <p>{t('footer_copyright')}</p>
          <p className="footer-version">Janadhwani Platform</p>
        </div>
      </div>
    </footer>
  );
};
