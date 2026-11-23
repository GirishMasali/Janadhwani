import React from 'react';
import { DepartmentStats } from '../../types/dashboard';
import { useLanguage } from '../../i18n/LanguageContext';

interface DepartmentBarChartProps {
  stats: DepartmentStats | null;
}

export const DepartmentBarChart: React.FC<DepartmentBarChartProps> = ({ stats }) => {
  const { language, t } = useLanguage();

  if (!stats || !stats.items || stats.items.length === 0) return null;

  const maxCount = Math.max(...stats.items.map((i) => i.count), 1);

  return (
    <div className="admin-chart-card" data-testid="department-bar-chart">
      <h3 className="chart-heading">🏢 {t('chart_department_title')}</h3>
      <div className="horizontal-bar-list">
        {stats.items.map((item) => {
          const barWidth = Math.round((item.count / maxCount) * 100);
          const deptName = language === 'kn' ? item.name_kn : item.name_en;

          return (
            <div key={item.code} className="dept-bar-row">
              <div className="dept-bar-label-group">
                <span className="dept-bar-name">{deptName}</span>
                <span className="dept-bar-count">
                  {item.count} ({item.percentage}%)
                </span>
              </div>
              <div className="bar-track">
                <div
                  className={`bar-fill bar-${item.code}`}
                  style={{ width: `${barWidth}%` }}
                  title={`${deptName}: ${item.count}`}
                />
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
