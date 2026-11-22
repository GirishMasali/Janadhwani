import React from 'react';
import { UrgencyLevel } from '../types';
import { useLanguage } from '../i18n/LanguageContext';

interface UrgencyBadgeProps {
  urgency: UrgencyLevel;
  showIcon?: boolean;
}

export const UrgencyBadge: React.FC<UrgencyBadgeProps> = ({ urgency, showIcon = true }) => {
  const { t } = useLanguage();

  const styles: Record<UrgencyLevel, { bg: string; text: string; border: string; icon: string }> = {
    low: {
      bg: 'var(--color-badge-low-bg)',
      text: 'var(--color-badge-low-text)',
      border: 'var(--color-badge-low-border)',
      icon: '🟢',
    },
    medium: {
      bg: 'var(--color-badge-med-bg)',
      text: 'var(--color-badge-med-text)',
      border: 'var(--color-badge-med-border)',
      icon: '🟡',
    },
    high: {
      bg: 'var(--color-badge-high-bg)',
      text: 'var(--color-badge-high-text)',
      border: 'var(--color-badge-high-border)',
      icon: '🟠',
    },
    critical: {
      bg: 'var(--color-badge-crit-bg)',
      text: 'var(--color-badge-crit-text)',
      border: 'var(--color-badge-crit-border)',
      icon: '🔴',
    },
  };

  const current = styles[urgency] || styles.medium;
  const labelKey = `urgency_${urgency}` as const;

  return (
    <span
      className="urgency-badge"
      style={{
        backgroundColor: current.bg,
        color: current.text,
        borderColor: current.border,
      }}
      data-testid={`urgency-badge-${urgency}`}
    >
      {showIcon && <span className="urgency-icon">{current.icon}</span>}
      <span className="urgency-text">{t(labelKey)}</span>
    </span>
  );
};
