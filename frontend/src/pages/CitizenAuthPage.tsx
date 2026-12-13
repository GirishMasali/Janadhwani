import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { UserCheck, UserPlus, Eye, EyeOff, ArrowRight } from 'lucide-react';
import { useLanguage } from '../i18n/LanguageContext';
import { authApi } from '../services/authApi';
import { useNotification } from '../components/ui/NotificationContext';
import { PageHeader } from '../components/ui/PageHeader';

export const CitizenAuthPage: React.FC = () => {
  const { language } = useLanguage();
  const { notify } = useNotification();
  const navigate = useNavigate();

  const [mode, setMode] = useState<'login' | 'register'>('login');
  const [username, setUsername] = useState('');
  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  React.useEffect(() => {
    if (authApi.getToken()) {
      navigate('/citizen/dashboard', { replace: true });
    }
  }, [navigate]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    if (username.trim().length < 3) {
      setError(
        language === 'kn'
          ? 'ಬಳಕೆದಾರ ಹೆಸರು ಕನಿಷ್ಠ 3 ಅಕ್ಷರಗಳಿರಬೇಕು.'
          : 'Username must be at least 3 characters.'
      );
      return;
    }
    if (password.length < 6) {
      setError(
        language === 'kn'
          ? 'ಪಾಸ್‌ವರ್ಡ್ ಕನಿಷ್ಠ 6 ಅಕ್ಷರಗಳಿರಬೇಕು.'
          : 'Password must be at least 6 characters.'
      );
      return;
    }
    if (mode === 'register' && fullName.trim().length < 2) {
      setError(
        language === 'kn' ? 'ದಯವಿಟ್ಟು ನಿಮ್ಮ ಪೂರ್ಣ ಹೆಸರನ್ನು ನಮೂದಿಸಿ.' : 'Please enter your full name.'
      );
      return;
    }

    setIsLoading(true);
    try {
      if (mode === 'register') {
        await authApi.register({
          username: username.trim(),
          full_name: fullName.trim(),
          email: email.trim() || undefined,
          password,
        });
        notify({
          type: 'success',
          message:
            language === 'kn' ? 'ನಾಗರಿಕ ಖಾತೆ ಯಶಸ್ವಿಯಾಗಿ ರಚಿಸಲಾಗಿದೆ!' : 'Citizen account created successfully.',
        });
      } else {
        await authApi.login({ username: username.trim(), password });
        notify({
          type: 'success',
          message: language === 'kn' ? 'ಲಾಗಿನ್ ಯಶಸ್ವಿಯಾಗಿದೆ.' : 'Signed in successfully.',
        });
      }
      navigate('/citizen/dashboard', { replace: true });
    } catch (err: any) {
      setError(err?.message || (language === 'kn' ? 'ದೃಢೀಕರಣ ವಿಫಲವಾಗಿದೆ.' : 'Authentication failed.'));
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="page-container container" data-testid="citizen-auth-page">
      <PageHeader
        eyebrow={language === 'kn' ? 'ನಾಗರಿಕ ಸೇವೆ' : 'Citizen Services'}
        title={language === 'kn' ? 'ನಾಗರಿಕ ಲಾಗಿನ್ ಮತ್ತು ನೋಂದಣಿ' : 'Citizen Login & Registration'}
        subtitle={
          language === 'kn'
            ? 'ನಿಮ್ಮ ಎಲ್ಲಾ ದೂರುಗಳನ್ನು ಒಂದೇ ಸ್ಥಳದಲ್ಲಿ ನಿರ್ವಹಿಸಲು ಮತ್ತು ಪರಿಶೀಲಿಸಲು ಸೈನ್ ಇನ್ ಮಾಡಿ.'
            : 'Sign in or register to view your grievance history, dashboard metrics, and feedback.'
        }
      />

      <div className="citizen-auth-card">
        <div className="auth-mode-tabs" role="tablist">
          <button
            type="button"
            role="tab"
            aria-selected={mode === 'login'}
            className={`auth-mode-tab ${mode === 'login' ? 'active' : ''}`}
            onClick={() => {
              setMode('login');
              setError(null);
            }}
            data-testid="tab-citizen-login"
          >
            <UserCheck size={16} aria-hidden="true" />
            <span>{language === 'kn' ? 'ಲಾಗಿನ್' : 'Login'}</span>
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={mode === 'register'}
            className={`auth-mode-tab ${mode === 'register' ? 'active' : ''}`}
            onClick={() => {
              setMode('register');
              setError(null);
            }}
            data-testid="tab-citizen-register"
          >
            <UserPlus size={16} aria-hidden="true" />
            <span>{language === 'kn' ? 'ಹೊಸ ನೋಂದಣಿ' : 'Register'}</span>
          </button>
        </div>

        {error && (
          <div className="form-error-banner" role="alert" data-testid="citizen-auth-error">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="citizen-auth-form">
          {mode === 'register' && (
            <>
              <div className="form-group">
                <label htmlFor="citizen-fullname" className="form-label">
                  {language === 'kn' ? 'ಪೂರ್ಣ ಹೆಸರು' : 'Full Name'} <span className="req-star">*</span>
                </label>
                <input
                  id="citizen-fullname"
                  type="text"
                  className="form-input"
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  required
                  data-testid="citizen-fullname-input"
                />
              </div>

              <div className="form-group">
                <label htmlFor="citizen-email" className="form-label">
                  {language === 'kn' ? 'ಇಮೇಲ್ (ಐಚ್ಛಿಕ)' : 'Email (Optional)'}
                </label>
                <input
                  id="citizen-email"
                  type="email"
                  className="form-input"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  data-testid="citizen-email-input"
                />
              </div>
            </>
          )}

          <div className="form-group">
            <label htmlFor="citizen-username" className="form-label">
              {language === 'kn' ? 'ಬಳಕೆದಾರ ಹೆಸರು' : 'Username'} <span className="req-star">*</span>
            </label>
            <input
              id="citizen-username"
              type="text"
              className="form-input"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              required
              autoComplete="username"
              data-testid="citizen-username-input"
            />
          </div>

          <div className="form-group">
            <label htmlFor="citizen-password" className="form-label">
              {language === 'kn' ? 'ಪಾಸ್‌ವರ್ಡ್' : 'Password'} <span className="req-star">*</span>
            </label>
            <div className="password-input-wrap">
              <input
                id="citizen-password"
                type={showPassword ? 'text' : 'password'}
                className="form-input password-input"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                autoComplete={mode === 'login' ? 'current-password' : 'new-password'}
                data-testid="citizen-password-input"
              />
              <button
                type="button"
                className="toggle-password-btn"
                onClick={() => setShowPassword((prev) => !prev)}
                aria-label={showPassword ? 'Hide password' : 'Show password'}
              >
                {showPassword ? <EyeOff size={16} /> : <Eye size={16} />}
              </button>
            </div>
          </div>

          <button
            type="submit"
            className="btn btn-primary role-btn"
            disabled={isLoading}
            data-testid="citizen-auth-submit-btn"
          >
            <span>
              {isLoading
                ? language === 'kn'
                  ? 'ಪ್ರಕ್ರಿಯೆಯಲ್ಲಿದೆ...'
                  : 'Please wait...'
                : mode === 'login'
                ? language === 'kn'
                  ? 'ಲಾಗಿನ್ ಮಾಡಿ'
                  : 'Sign In'
                : language === 'kn'
                ? 'ಖಾತೆ ರಚಿಸಿ'
                : 'Create Account'}
            </span>
            <ArrowRight size={16} aria-hidden="true" />
          </button>
        </form>

        <div className="citizen-auth-guest-note">
          <Link to="/submit">
            {language === 'kn'
              ? 'ಲಾಗಿನ್ ಇಲ್ಲದೆಯೇ ನೇರವಾಗಿ ದೂರು ಸಲ್ಲಿಸಲು ಇಲ್ಲಿ ಕ್ಲಿಕ್ ಮಾಡಿ →'
              : 'Prefer quick filing? Submit a grievance without signing in →'}
          </Link>
        </div>
      </div>
    </div>
  );
};
