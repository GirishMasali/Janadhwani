import React from 'react';
import { UrgencyStats } from '../../types/dashboard';
import { useLanguage } from '../../i18n/LanguageContext';

interface UrgencyDonutChartProps {
  stats: UrgencyStats | null;
}

export const UrgencyDonutChart: React.FC<UrgencyDonutChartProps> = ({ stats }) => {
  const { t } = useLanguage();

  if (!stats || !stats.items || stats.items.length === 0) return null;

  const colors: Record<string, string> = {
    low: '#10b981',
    medium: '#f59e0b',
    high: '#f97316',
    critical: '#ef4444',
  };

  // SVG Donut calculation
  const total = stats.total || 1;
  let accumulatedAngle = 0;

  const segments = stats.items.map((item) => {
    const angle = (item.count / total) * 360;
    const startAngle = accumulatedAngle;
    accumulatedAngle += angle;
    return {
      ...item,
      color: colors[item.urgency] || '#94a3b8',
      startAngle,
      angle,
    };
  });

  return (
    <div className="admin-chart-card" data-testid="urgency-donut-chart">
      <h3 className="chart-heading">⚡ {t('chart_urgency_title')}</h3>
      <div className="donut-content-layout">
        <div className="donut-svg-wrapper">
          <svg viewBox="0 0 100 100" className="donut-svg">
            <circle cx="50" cy="50" r="38" fill="transparent" stroke="#e2e8f0" strokeWidth="18" />
            {segments.map((seg, idx) => {
              // Stroke-dasharray computation: dash, gap
              const circumference = 2 * Math.PI * 38;
              const strokeLength = (seg.count / total) * circumference;
              const strokeOffset = circumference - (seg.startAngle / 360) * circumference;

              return (
                <circle
                  key={idx}
                  cx="50"
                  cy="50"
                  r="38"
                  fill="transparent"
                  stroke={seg.color}
                  strokeWidth="18"
                  strokeDasharray={`${strokeLength} ${circumference}`}
                  strokeDashoffset={strokeOffset}
                  transform="rotate(-90 50 50)"
                />
              );
            })}
            <text x="50" y="48" textAnchor="middle" className="donut-center-total">
              {total}
            </text>
            <text x="50" y="60" textAnchor="middle" className="donut-center-label">
              Total
            </text>
          </svg>
        </div>

        <div className="donut-legend">
          {stats.items.map((item) => {
            const labelKey = `urgency_${item.urgency}` as const;
            return (
              <div key={item.urgency} className="legend-row">
                <span
                  className="legend-color-dot"
                  style={{ backgroundColor: colors[item.urgency] }}
                />
                <span className="legend-name">{t(labelKey)}:</span>
                <span className="legend-val">
                  {item.count} ({item.percentage}%)
                </span>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};
