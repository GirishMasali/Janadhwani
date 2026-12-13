import React, { useEffect, useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { FilePlus2, SearchCheck, ListOrdered, LogOut } from 'lucide-react';
import { useLanguage } from '../i18n/LanguageContext';
import { authApi } from '../services/authApi';
import { api } from '../services/api';
import { CitizenSummary, CitizenUser, Complaint } from '../types';
import { PageHeader } from '../components/ui/PageHeader';
import { LoadingSkeleton } from '../components/ui/LoadingSkeleton';
import { EmptyState } from '../components/ui/EmptyState';
import { GrievanceStatusBadge } from '../components/ui/GrievanceStatusBadge';
import { UrgencyBadge } from '../components/UrgencyBadge';
import { formatDateTime, getDepartmentDisplayName } from '../utils/formatters';

export const CitizenDashboardPage: React.FC = () => {
  const { language } = useLanguage();
  const navigate = useNavigate();

  const [user, setUser] = useState<CitizenUser | null>(authApi.getStoredUser());
  const [summary, setSummary] = useState<CitizenSummary | null>(null);
  const [recentComplaints, setRecentComplaints] = useState<Complaint[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const token = authApi.getToken();
    if (!token) {
      navigate('/citizen/auth', { replace: true });
      return;
    }

    let mounted = true;
    async function load() {
      try {
        const [me, sum, list] = await Promise.all([
          authApi.getMe(),
          api.getMySummary(),
          api.getMyComplaints(),
        ]);
        if (!mounted) return;
        if (me) setUser(me);
        setSummary(sum);
        setRecentComplaints(list.slice(0, 5));
      } catch (err: any) {
        if (!mounted) return;
        setError(err?.message || 'Could not load dashboard data.');
      } finally {
        if (mounted) setLoading(false);
      }
    }
    load();
    return () => {
      mounted = false;
    };
  }, [navigate]);

  const handleLogout = async () => {
    await authApi.logout();
    navigate('/citizen/auth', { replace: true });
  };

  return (
    <div className="page-container container" data-testid="citizen-dashboard-page">
      <PageHeader
        eyebrow={language === 'kn' ? 'ನಾಗರಿಕ ಡ್ಯಾಶ್‌ಬೋರ್ಡ್' : 'Citizen Dashboard'}
        title={
          language === 'kn'
            ? `ಸ್ವಾಗತ, ${user?.full_name || user?.username || 'ನಾಗರಿಕರು'}`
            : `Welcome, ${user?.full_name || user?.username || 'Citizen'}`
        }
        subtitle={
          language === 'kn'
            ? 'ನಿಮ್ಮ ಸಲ್ಲಿಸಿದ ಕುಂದುಕೊರತೆಗಳ ಸಾರಾಂಶ ಮತ್ತು ಇತ್ತೀಚಿನ ಪ್ರಗತಿ.'
            : 'Real-time overview of your submitted civic grievances and municipal updates.'
        }
        actions={
          <div className="citizen-dash-actions">
            <button type="button" className="btn btn-saffron btn-sm" onClick={() => navigate('/submit')}>
              <FilePlus2 size={15} aria-hidden="true" />
              <span>{language === 'kn' ? 'ಹೊಸ ದೂರು' : 'Submit Grievance'}</span>
            </button>
            <button type="button" className="btn btn-outline btn-sm" onClick={() => navigate('/track')}>
              <SearchCheck size={15} aria-hidden="true" />
              <span>{language === 'kn' ? 'ಟ್ರ್ಯಾಕ್ ಮಾಡಿ' : 'Track ID'}</span>
            </button>
            <button type="button" className="btn btn-outline btn-sm" onClick={handleLogout} data-testid="citizen-logout-btn">
              <LogOut size={15} aria-hidden="true" />
              <span>{language === 'kn' ? 'ಲಾಗ್‌ಔಟ್' : 'Logout'}</span>
            </button>
          </div>
        }
      />

      {error && (
        <div className="form-error-banner" role="alert">
          {error}
        </div>
      )}

      {loading ? (
        <LoadingSkeleton variant="kpi" count={5} />
      ) : summary ? (
        <div className="citizen-kpi-grid" data-testid="citizen-kpi-grid">
          <div className="gov-stat-card">
            <span className="gov-stat-label">{language === 'kn' ? 'ಒಟ್ಟು ದೂರುಗಳು' : 'Total Submitted'}</span>
            <strong className="gov-stat-val">{summary.total_complaints}</strong>
          </div>
          <div className="gov-stat-card">
            <span className="gov-stat-label">{language === 'kn' ? 'ಹೊಸದಾಗಿ ದಾಖಲಾದವು' : 'Newly Registered'}</span>
            <strong className="gov-stat-val">{summary.submitted_complaints}</strong>
          </div>
          <div className="gov-stat-card">
            <span className="gov-stat-label">{language === 'kn' ? 'ಪ್ರಗತಿಯಲ್ಲಿದೆ' : 'In Progress'}</span>
            <strong className="gov-stat-val">{summary.in_progress_complaints}</strong>
          </div>
          <div className="gov-stat-card">
            <span className="gov-stat-label">{language === 'kn' ? 'ಪರಿಹರಿಸಲಾಗಿದೆ' : 'Resolved'}</span>
            <strong className="gov-stat-val text-success">{summary.resolved_complaints}</strong>
          </div>
          <div className="gov-stat-card">
            <span className="gov-stat-label">{language === 'kn' ? 'ತುರ್ತು ದೂರುಗಳು' : 'Critical'}</span>
            <strong className="gov-stat-val text-danger">{summary.critical_complaints}</strong>
          </div>
        </div>
      ) : null}

      <section className="citizen-recent-section">
        <div className="section-top-row">
          <h2>{language === 'kn' ? 'ಇತ್ತೀಚಿನ ದೂರು ಚಟುವಟಿಕೆ' : 'Recent Grievance Activity'}</h2>
          <Link to="/citizen/grievances" className="view-all-link">
            <ListOrdered size={15} aria-hidden="true" />
            <span>{language === 'kn' ? 'ಎಲ್ಲಾ ದೂರುಗಳನ್ನು ನೋಡಿ' : 'View All My Grievances'}</span>
          </Link>
        </div>

        {loading ? (
          <LoadingSkeleton variant="table" count={3} />
        ) : recentComplaints.length === 0 ? (
          <EmptyState
            title={language === 'kn' ? 'ಇನ್ನೂ ಯಾವುದೇ ದೂರುಗಳು ದಾಖಲಾಗಿಲ್ಲ' : 'No grievances submitted yet'}
            description={
              language === 'kn'
                ? 'ನಿಮ್ಮ ಖಾತೆಯೊಂದಿಗೆ ಲಿಂಕ್ ಮಾಡಲಾದ ದೂರುಗಳು ಇಲ್ಲಿ ಕಾಣಿಸುತ್ತವೆ.'
                : 'Grievances submitted while signed in will appear here automatically.'
            }
            action={
              <button type="button" className="btn btn-primary btn-sm" onClick={() => navigate('/submit')}>
                {language === 'kn' ? 'ಮೊದಲ ದೂರು ಸಲ್ಲಿಸಿ' : 'Submit First Grievance'}
              </button>
            }
          />
        ) : (
          <div className="citizen-grievances-list">
            {recentComplaints.map((c) => (
              <div key={c.id} className="citizen-grievance-row">
                <div className="row-main">
                  <div className="row-meta">
                    <span className="detail-tag">{c.tracking_id}</span>
                    <GrievanceStatusBadge status={c.status} />
                    <UrgencyBadge urgency={c.urgency} />
                    <span className="row-date">{formatDateTime(c.created_at, language)}</span>
                  </div>
                  <p className="row-text">{c.complaint_text}</p>
                  <span className="row-dept">{getDepartmentDisplayName(c, language)}</span>
                </div>
                <div className="row-action">
                  <button
                    type="button"
                    className="btn btn-outline btn-sm"
                    onClick={() => navigate(`/track?id=${encodeURIComponent(c.tracking_id)}`)}
                  >
                    {language === 'kn' ? 'ವಿವರ ನೋಡಿ' : 'View & Track'}
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
};
