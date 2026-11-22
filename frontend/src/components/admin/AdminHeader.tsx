import React from 'react';
import { Link } from 'react-router-dom';
import { useLanguage } from '../../i18n/LanguageContext';

export const AdminHeader: React.FC = () => {
  const { language, toggleLanguage, t } = useLanguage();

  return (
    <header className="admin-header" data-testid="admin-header">
      <div className="container admin-header-container">
        <div className="admin-brand-group">
          <Link to="/admin" className="admin-brand-link">
            <span className="admin-badge-icon">🏛️</span>
            <div>
              <h1 className="admin-brand-title">{t('admin_portal_title')}</h1>
              <p className="admin-brand-subtitle">{t('admin_portal_tagline')}</p>
            </div>
          </Link>
        </div>

        <div className="admin-actions">
          <Link to="/" className="btn-citizen-portal-link" data-testid="link-citizen-portal">
            👥 {language === 'kn' ? 'ನಾಗರಿಕ ಪೋರ್ಟಲ್' : 'Citizen Portal'}
          </Link>
          <button
            type="button"
            className="lang-switcher-btn admin-lang-btn"
            onClick={toggleLanguage}
            data-testid="admin-language-toggle-btn"
          >
            <span>🌐</span>
            <span>{t('switch_language')}</span>
          </button>
          <div className="admin-officer-pill">
            <span className="officer-avatar">👮</span>
            <span className="officer-role">Ward Nodal Officer</span>
          </div>
        </div>
      </div>
    </header>
  );
};
