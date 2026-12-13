import React, { useState } from 'react';
import { useNavigate, useLocation, Link } from 'react-router-dom';
import { Landmark, Globe, Lock, User, KeyRound, Eye, EyeOff, ShieldAlert, ArrowLeft, ShieldCheck } from 'lucide-react';
import { useLanguage } from '../i18n/LanguageContext';

export const OfficerLoginPage: React.FC = () => {
  const { language, toggleLanguage, t } = useLanguage();
  const navigate = useNavigate();
  const location = useLocation();

  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [showPassword, setShowPassword] = useState(false);
  const [isLoading, setIsLoading] = useState(false);

  React.useEffect(() => {
    if (sessionStorage.getItem('nodal_officer_authenticated') === 'true') {
      navigate('/admin', { replace: true });
    }
  }, [navigate]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    const trimmedUsername = username.trim();
    if (!trimmedUsername || !password) {
      setError(
        language === 'kn'
          ? 'ದಯವಿಟ್ಟು ಬಳಕೆದಾರ ಹೆಸರು ಮತ್ತು ಪಾಸ್‌ವರ್ಡ್ ನಮೂದಿಸಿ.'
          : 'Please enter both officer username and password.'
      );
      return;
    }

    setIsLoading(true);
    try {
      const res = await fetch('/api/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username: trimmedUsername, password }),
      });

      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        setError(
          language === 'kn'
            ? 'ಅಮಾನ್ಯ ರುಜುವಾತುಗಳು. ವಾರ್ಡ್ ನೋಡಲ್ ಅಧಿಕಾರಿಗಳಿಗೆ ಮಾತ್ರ ಪ್ರವೇಶವಿದೆ.'
            : data.detail || 'Invalid credentials. Only authorized Ward Nodal Officers may access.'
        );
        setIsLoading(false);
        return;
      }

      const role = data?.user?.role || '';
      if (!['admin', 'officer', 'staff'].includes(role)) {
        setError(
          language === 'kn'
            ? 'ಈ ಪೋರ್ಟಲ್ ಅಧಿಕೃತ ವಾರ್ಡ್ ನೋಡಲ್ ಅಧಿಕಾರಿಗಳಿಗೆ ಮಾತ್ರ ಸೀಮಿತವಾಗಿದೆ.'
            : 'Access denied. Officer or Administrator privileges are required.'
        );
        setIsLoading(false);
        return;
      }

      sessionStorage.setItem('nodal_officer_authenticated', 'true');
      sessionStorage.setItem('nodal_officer_token', data.access_token);
      sessionStorage.setItem('nodal_officer_username', data.user.username);
      sessionStorage.setItem('nodal_officer_role', data.user.full_name || 'Ward Nodal Officer');
      sessionStorage.setItem('nodal_officer_login_time', new Date().toISOString());

      const from = (location.state as any)?.from?.pathname || '/admin';
      navigate(from, { replace: true });
    } catch {
      setError(
        language === 'kn'
          ? 'ದೃಢೀಕರಣ ಸರ್ವರ್ ಸಂಪರ್ಕಿಸಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ. ದಯವಿಟ್ಟು ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.'
          : 'Unable to reach authentication service. Please verify server connectivity.'
      );
      setIsLoading(false);
    }
  };

  return (
    <div className="officer-login-page" data-testid="officer-login-page">
      <header className="officer-login-header">
        <div className="login-header-inner">
          <Link to="/" className="login-brand-link" title={t('app_name')}>
            <div className="civic-seal mini-seal" aria-hidden="true">
              <span className="seal-char">ಜನ</span>
            </div>
            <div className="login-brand-titles">
              <span className="login-brand-main">{t('app_name')}</span>
              <span className="login-brand-sub">{t('gov_portal_banner')}</span>
            </div>
          </Link>

          <button
            type="button"
            className="lang-switcher-btn login-lang-btn"
            onClick={toggleLanguage}
            data-testid="login-language-toggle-btn"
            aria-label="Toggle language"
          >
            <Globe size={15} aria-hidden="true" />
            <span>{t('switch_language')}</span>
          </button>
        </div>
      </header>

      <main className="officer-login-container">
        <div className="officer-login-card" data-testid="officer-login-card">
          <div className="login-card-header">
            <div className="officer-badge-emblem" aria-hidden="true">
              <Landmark size={28} color="#FFFFFF" />
            </div>
            <h1 className="login-card-title">{t('officer_login_title')}</h1>
            <p className="login-card-subtitle">{t('officer_login_subtitle')}</p>
            <div className="restricted-badge">
              <Lock size={12} aria-hidden="true" />
              <span>{t('officer_login_restricted')}</span>
            </div>
          </div>

          {error && (
            <div className="login-error-alert" role="alert" data-testid="officer-login-error">
              <ShieldAlert size={18} aria-hidden="true" />
              <span className="error-text">{error}</span>
            </div>
          )}

          <form onSubmit={handleSubmit} className="officer-login-form" data-testid="officer-login-form">
            <div className="form-group">
              <label htmlFor="officer-username" className="form-label">
                <User size={15} aria-hidden="true" />
                <span>{t('officer_username_label')}</span>
              </label>
              <input
                id="officer-username"
                type="text"
                className="form-input login-input"
                placeholder={language === 'kn' ? 'ಅಧಿಕಾರಿ ಬಳಕೆದಾರ ಹೆಸರು' : 'Enter officer username'}
                value={username}
                onChange={(e) => {
                  setUsername(e.target.value);
                  if (error) setError(null);
                }}
                required
                autoComplete="username"
                autoFocus
                data-testid="officer-username-input"
              />
            </div>

            <div className="form-group">
              <label htmlFor="officer-password" className="form-label">
                <KeyRound size={15} aria-hidden="true" />
                <span>{t('officer_password_label')}</span>
              </label>
              <div className="password-input-wrap">
                <input
                  id="officer-password"
                  type={showPassword ? 'text' : 'password'}
                  className="form-input login-input password-input"
                  placeholder="••••••••"
                  value={password}
                  onChange={(e) => {
                    setPassword(e.target.value);
                    if (error) setError(null);
                  }}
                  required
                  autoComplete="current-password"
                  data-testid="officer-password-input"
                />
                <button
                  type="button"
                  className="toggle-password-btn"
                  onClick={() => setShowPassword(!showPassword)}
                  aria-label={showPassword ? 'Hide password' : 'Show password'}
                  tabIndex={-1}
                >
                  {showPassword ? <EyeOff size={16} /> : <Eye size={16} />}
                </button>
              </div>
            </div>

            <button
              type="submit"
              className="btn btn-official login-submit-btn"
              disabled={isLoading}
              data-testid="officer-login-btn"
            >
              <ShieldCheck size={17} aria-hidden="true" />
              <span>
                {isLoading
                  ? language === 'kn'
                    ? 'ಪರಿಶೀಲಿಸಲಾಗುತ್ತಿದೆ...'
                    : 'Verifying...'
                  : t('officer_login_btn')}
              </span>
            </button>
          </form>

          <div className="login-card-footer">
            <Link to="/" className="back-to-citizen-link" data-testid="back-to-citizen-btn">
              <ArrowLeft size={14} aria-hidden="true" />
              <span>{t('back_to_portal')}</span>
            </Link>
          </div>
        </div>

        <div className="officer-security-disclaimer">
          {language === 'kn'
            ? 'ಈ ಪೋರ್ಟಲ್ ಅಧಿಕೃತ ವಾರ್ಡ್ ನೋಡಲ್ ಅಧಿಕಾರಿಗಳಿಗೆ ಮಾತ್ರ ಸೀಮಿತವಾಗಿದೆ. ಎಲ್ಲಾ ಕ್ರಿಯೆಗಳನ್ನು ಆಡಿಟ್ ಲಾಗ್‌ನಲ್ಲಿ ದಾಖಲಿಸಲಾಗುತ್ತದೆ.'
            : 'Restricted to authorized Municipal Ward Nodal Officers. All administrative status changes are recorded in the audit log.'}
        </div>
      </main>
    </div>
  );
};
