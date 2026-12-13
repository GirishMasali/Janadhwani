import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Search, ArrowLeft } from 'lucide-react';
import { useLanguage } from '../i18n/LanguageContext';
import { authApi } from '../services/authApi';
import { api } from '../services/api';
import { Complaint } from '../types';
import { PageHeader } from '../components/ui/PageHeader';
import { LoadingSkeleton } from '../components/ui/LoadingSkeleton';
import { EmptyState } from '../components/ui/EmptyState';
import { GrievanceStatusBadge } from '../components/ui/GrievanceStatusBadge';
import { UrgencyBadge } from '../components/UrgencyBadge';
import { formatDateTime, getDepartmentDisplayName } from '../utils/formatters';

export const MyGrievancesPage: React.FC = () => {
  const { language } = useLanguage();
  const navigate = useNavigate();

  const [complaints, setComplaints] = useState<Complaint[]>([]);
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!authApi.getToken()) {
      navigate('/citizen/auth', { replace: true });
      return;
    }

    let mounted = true;
    async function load() {
      setLoading(true);
      try {
        const list = await api.getMyComplaints({
          status: statusFilter || undefined,
          search: search.trim() || undefined,
        });
        if (mounted) setComplaints(list);
      } catch {
        if (mounted) setComplaints([]);
      } finally {
        if (mounted) setLoading(false);
      }
    }
    load();
    return () => {
      mounted = false;
    };
  }, [navigate, statusFilter, search]);

  return (
    <div className="page-container container" data-testid="my-grievances-page">
      <PageHeader
        eyebrow={language === 'kn' ? 'ನಾಗರಿಕ ದಾಖಲೆಗಳು' : 'Citizen Records'}
        title={language === 'kn' ? 'ನನ್ನ ದೂರುಗಳ ಇತಿಹಾಸ' : 'My Grievances'}
        subtitle={
          language === 'kn'
            ? 'ನೀವು ಸಲ್ಲಿಸಿದ ಎಲ್ಲಾ ದೂರುಗಳನ್ನು ಹುಡುಕಿ ಮತ್ತು ಪರಿಶೀಲಿಸಿ.'
            : 'Search and filter all grievances submitted under your citizen account.'
        }
        actions={
          <button
            type="button"
            className="btn btn-outline btn-sm"
            onClick={() => navigate('/citizen/dashboard')}
          >
            <ArrowLeft size={15} aria-hidden="true" />
            <span>{language === 'kn' ? 'ಡ್ಯಾಶ್‌ಬೋರ್ಡ್' : 'Dashboard'}</span>
          </button>
        }
      />

      <div className="my-grievances-filters">
        <div className="filter-search-box">
          <Search size={16} className="search-icon-svg" aria-hidden="true" />
          <input
            type="text"
            className="filter-search-input"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder={language === 'kn' ? 'ದೂರಿನ ಪಠ್ಯ ಅಥವಾ ಪ್ರದೇಶ ಹುಡುಕಿ...' : 'Search by text or area...'}
            data-testid="my-grievances-search"
          />
        </div>
        <select
          className="filter-select"
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          data-testid="my-grievances-status-filter"
          aria-label="Filter by status"
        >
          <option value="">{language === 'kn' ? 'ಎಲ್ಲಾ ಸ್ಥಿತಿಗಳು' : 'All Statuses'}</option>
          <option value="submitted">{language === 'kn' ? 'ದಾಖಲಾಗಿದೆ' : 'Registered'}</option>
          <option value="in_progress">{language === 'kn' ? 'ಪರಿಶೀಲನೆಯಲ್ಲಿದೆ' : 'In Progress'}</option>
          <option value="resolved">{language === 'kn' ? 'ಪರಿಹರಿಸಲಾಗಿದೆ' : 'Resolved'}</option>
          <option value="rejected">{language === 'kn' ? 'ತಿರಸ್ಕರಿಸಲಾಗಿದೆ' : 'Rejected'}</option>
        </select>
      </div>

      {loading ? (
        <LoadingSkeleton variant="table" count={4} />
      ) : complaints.length === 0 ? (
        <EmptyState
          title={language === 'kn' ? 'ಯಾವುದೇ ದೂರುಗಳು ಕಂಡುಬಂದಿಲ್ಲ' : 'No matching grievances found'}
          description={
            language === 'kn'
              ? 'ಫಿಲ್ಟರ್‌ಗಳನ್ನು ಬದಲಾಯಿಸಿ ಅಥವಾ ಹೊಸ ದೂರನ್ನು ದಾಖಲಿಸಿ.'
              : 'Try adjusting your search filter or register a new grievance.'
          }
          action={
            <button type="button" className="btn btn-primary btn-sm" onClick={() => navigate('/submit')}>
              {language === 'kn' ? 'ಹೊಸ ದೂರು ಸಲ್ಲಿಸಿ' : 'Submit Grievance'}
            </button>
          }
        />
      ) : (
        <div className="citizen-grievances-list">
          {complaints.map((c) => (
            <div key={c.id} className="citizen-grievance-row">
              <div className="row-main">
                <div className="row-meta">
                  <span className="detail-tag">{c.tracking_id}</span>
                  <GrievanceStatusBadge status={c.status} />
                  <UrgencyBadge urgency={c.urgency} />
                  <span className="row-date">{formatDateTime(c.created_at, language)}</span>
                </div>
                <p className="row-text">{c.complaint_text}</p>
                <span className="row-dept">
                  {getDepartmentDisplayName(c, language)} • {c.ward || c.area || ''}
                </span>
              </div>
              <div className="row-action">
                <button
                  type="button"
                  className="btn btn-primary btn-sm"
                  onClick={() => navigate(`/track?id=${encodeURIComponent(c.tracking_id)}`)}
                >
                  {language === 'kn' ? 'ವಿವರ & ಪ್ರತಿಕ್ರಿಯೆ' : 'Details & Feedback'}
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
