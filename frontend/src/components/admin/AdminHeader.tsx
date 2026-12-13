import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Landmark, Users, Globe, Shield, LogOut } from 'lucide-react';
import { useLanguage } from '../../i18n/LanguageContext';

export const AdminHeader: React.FC = () => {
  const { language, toggleLanguage, t } = useLanguage();
  const navigate = useNavigate();

  const handleLogout = () => {
    sessionStorage.removeItem('nodal_officer_authenticated');
    sessionStorage.removeItem('nodal_officer_token');
    sessionStorage.removeItem('nodal_officer_username');
    sessionStorage.removeItem('nodal_officer_role');
    sessionStorage.removeItem('nodal_officer_login_time');
    navigate('/login', { replace: true });
  };

  return (
    <header className="admin-header" data-testid="admin-header">
      <div className="container admin-header-container">
        <div className="admin-brand-group">
          <Link to="/admin" className="admin-brand-link">
            <span className="admin-badge-icon" aria-hidden="true">
              <Landmark size={24} />
            </span>
            <div>
              <h1 className="admin-brand-title">{t('admin_portal_title')}</h1>
              <p className="admin-brand-subtitle">{t('admin_portal_tagline')}</p>
            </div>
          </Link>
        </div>

        <div className="admin-actions">
          <Link to="/" className="btn-citizen-portal-link" data-testid="link-citizen-portal">
            <Users size={15} aria-hidden="true" />
            <span>{language === 'kn' ? 'ನಾಗರಿಕ ಪೋರ್ಟಲ್' : 'Citizen Portal'}</span>
          </Link>
          <button
            type="button"
            className="lang-switcher-btn admin-lang-btn"
            onClick={toggleLanguage}
            data-testid="admin-language-toggle-btn"
          >
            <Globe size={15} aria-hidden="true" />
            <span>{t('switch_language')}</span>
          </button>
          <div className="admin-officer-pill">
            <Shield size={14} aria-hidden="true" />
            <span className="officer-role">Ward Nodal Officer</span>
          </div>
          <button
            type="button"
            className="btn-officer-logout"
            onClick={handleLogout}
            data-testid="officer-logout-btn"
            title={t('officer_logout')}
          >
            <LogOut size={15} aria-hidden="true" />
            <span>{t('officer_logout')}</span>
          </button>
        </div>
      </div>
    </header>
  );
};
