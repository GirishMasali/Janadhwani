import React from 'react';
import { useLanguage } from '../../i18n/LanguageContext';
import { getStatusDisplayName } from '../../utils/formatters';

interface GrievanceStatusBadgeProps {
  status: string;
}

export const GrievanceStatusBadge: React.FC<GrievanceStatusBadgeProps> = ({ status }) => {
  const { language } = useLanguage();
  const normalized = (status || 'submitted').toLowerCase();

  let tone = 'neutral';
  if (normalized === 'submitted' || normalized === 'registered') tone = 'registered';
  else if (normalized === 'acknowledged') tone = 'acknowledged';
  else if (normalized === 'in_progress') tone = 'in-progress';
  else if (normalized === 'escalated') tone = 'escalated';
  else if (normalized === 'resolved' || normalized === 'closed') tone = 'resolved';
  else if (normalized === 'rejected') tone = 'rejected';

  return (
    <span className={`gov-status-badge gov-status-${tone}`} data-testid={`status-badge-${normalized}`}>
      {getStatusDisplayName(normalized, language)}
    </span>
  );
};
