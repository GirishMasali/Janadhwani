import React from 'react';
import { AlertTriangle, Eye } from 'lucide-react';
import { Complaint } from '../../types';
import { useLanguage } from '../../i18n/LanguageContext';
import { EmptyState } from '../ui/EmptyState';
import { UrgencyBadge } from '../UrgencyBadge';
import { GrievanceStatusBadge } from '../ui/GrievanceStatusBadge';
import { formatDateTime, getDepartmentDisplayName } from '../../utils/formatters';

interface EscalationsViewProps {
  complaints: Complaint[];
  onInspect: (complaint: Complaint) => void;
}

export const EscalationsView: React.FC<EscalationsViewProps> = ({ complaints, onInspect }) => {
  const { language, t } = useLanguage();

  const escalatedList = complaints.filter(
    (c) => c.status === 'escalated' || (c.urgency === 'critical' && c.status !== 'resolved' && c.status !== 'closed')
  );

  return (
    <div className="escalations-view" data-testid="escalations-view">
      <div className="clusters-header-banner">
        <div>
          <h3 className="clusters-heading">
            <AlertTriangle size={18} aria-hidden="true" />
            <span>{language === 'kn' ? 'ಉನ್ನತೀಕರಿಸಿದ ಮತ್ತು ತುರ್ತು ದೂರುಗಳು' : 'Escalation Management'}</span>
          </h3>
          <p className="clusters-subtext">
            {language === 'kn'
              ? 'ಉನ್ನತೀಕರಿಸಲಾದ ದೂರುಗಳು ಮತ್ತು ತೀವ್ರ ತುರ್ತು ಪ್ರಕರಣಗಳ ಮೇಲ್ವಿಚಾರಣೆ.'
              : 'Monitor escalated cases and unresolved critical life-safety grievances requiring priority action.'}
          </p>
        </div>
        <div className="clusters-rate-badge">
          <span className="rate-num">{escalatedList.length}</span>
          <span className="rate-label">{language === 'kn' ? 'ಪ್ರಕರಣಗಳು' : 'Priority Cases'}</span>
        </div>
      </div>

      {escalatedList.length === 0 ? (
        <EmptyState
          title={language === 'kn' ? 'ಯಾವುದೇ ಉನ್ನತೀಕರಿಸಿದ ದೂರುಗಳಿಲ್ಲ' : 'No Active Escalations'}
          description={
            language === 'kn'
              ? 'ಪ್ರಸ್ತುತ ಯಾವುದೇ ಬಾಕಿ ಉನ್ನತೀಕರಿಸಿದ ಅಥವಾ ಗಂಭೀರ ತುರ್ತು ದೂರುಗಳಿಲ್ಲ.'
              : 'There are currently no escalated or unresolved critical grievances.'
          }
        />
      ) : (
        <div className="citizen-grievances-list">
          {escalatedList.map((c) => (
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
                  {getDepartmentDisplayName(c, language)} • {c.ward || 'Bengaluru'}
                </span>
              </div>
              <div className="row-action">
                <button
                  type="button"
                  className="btn btn-primary btn-sm"
                  onClick={() => onInspect(c)}
                >
                  <Eye size={14} aria-hidden="true" />
                  <span>{t('btn_inspect')}</span>
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
