import React from 'react';
import { MapPin, AlertTriangle } from 'lucide-react';
import { useLanguage } from '../../i18n/LanguageContext';
import { EmptyState } from '../ui/EmptyState';

export interface WardHotspot {
  ward: string;
  ward_kn?: string;
  area: string;
  total_complaints: number;
  pending_complaints: number;
  resolved_complaints: number;
  critical_count: number;
  high_count: number;
  severity_index: number;
  top_department: string;
  top_department_kn?: string;
  is_chronic: boolean;
  latitude?: number;
  longitude?: number;
}

interface LocationHotspotsViewProps {
  hotspots?: WardHotspot[];
}

export const LocationHotspotsView: React.FC<LocationHotspotsViewProps> = ({ hotspots }) => {
  const { language, t } = useLanguage();

  // Preserve fallback ONLY if hotspots prop is undefined (e.g. standalone unit test)
  const fallbackHotspots: WardHotspot[] = [
    {
      ward: 'Ward 150 - Bellandur',
      ward_kn: 'ವಾರ್ಡ್ ೧೫೦ - ಬೆಳ್ಳಂದೂರು',
      area: 'Bellandur / Green Glen',
      total_complaints: 12,
      pending_complaints: 7,
      resolved_complaints: 5,
      critical_count: 3,
      high_count: 5,
      severity_index: 28.5,
      top_department: 'water_supply',
      top_department_kn: 'ಜಲಮಂಡಳಿ (BWSSB)',
      is_chronic: true,
      latitude: 12.9257,
      longitude: 77.6766,
    },
  ];

  const list = hotspots !== undefined ? hotspots : fallbackHotspots;

  return (
    <div className="location-hotspots-container" data-testid="location-hotspots-view">
      <div className="hotspots-header-banner">
        <div>
          <h3 className="hotspots-title">
            <MapPin size={18} aria-hidden="true" />
            <span>{t('hotspots_title')}</span>
          </h3>
          <p className="hotspots-subtitle">{t('hotspots_subtitle')}</p>
        </div>
        <div className="hotspots-legend">
          <span className="legend-dot chronic"></span>
          <span>{t('chronic_badge')}</span>
        </div>
      </div>

      {list.length === 0 ? (
        <EmptyState
          title={language === 'kn' ? 'ವಾರ್ಡ್ ಹಾಟ್‌ಸ್ಪಾಟ್ ಡೇಟಾ ಲಭ್ಯವಿಲ್ಲ' : 'No Ward Hotspots Yet'}
          description={
            language === 'kn'
              ? 'ವಾರ್ಡ್ ಮಾಹಿತಿಯೊಂದಿಗೆ ದೂರುಗಳು ದಾಖಲಾದಾಗ ಪ್ರಾದೇಶಿಕ ತೀವ್ರತೆಯ ಹಾಟ್‌ಸ್ಪಾಟ್‌ಗಳು ಕಾಣಿಸುತ್ತವೆ.'
              : 'Spatial ward severity hotspots appear automatically as grievances with ward metadata are recorded.'
          }
        />
      ) : (
        <div className="hotspots-grid">
          {list.map((h, idx) => {
            const deptDisplay = language === 'kn' && h.top_department_kn ? h.top_department_kn : h.top_department;
            const wardDisplay = language === 'kn' && h.ward_kn ? h.ward_kn : h.ward;
            const maxBar = Math.min(100, Math.round((h.severity_index / 30) * 100));

            return (
              <div
                key={idx}
                className={`hotspot-card ${h.is_chronic ? 'hotspot-chronic' : ''}`}
                data-testid={`hotspot-card-${idx}`}
              >
                <div className="hotspot-card-top">
                  <div>
                    <h4 className="hotspot-ward-title">{wardDisplay}</h4>
                    <span className="hotspot-area-sub">{h.area}</span>
                  </div>
                  {h.is_chronic && (
                    <span className="chronic-pill" data-testid="chronic-tag">
                      <AlertTriangle size={12} aria-hidden="true" />
                      <span>{t('chronic_badge')}</span>
                    </span>
                  )}
                </div>

                <div className="severity-meter-wrap">
                  <div className="severity-label-row">
                    <span>{t('th_severity_index')}</span>
                    <span className="severity-score-val">{h.severity_index}</span>
                  </div>
                  <div className="severity-track">
                    <div
                      className="severity-bar"
                      style={{
                        width: `${maxBar}%`,
                        backgroundColor:
                          h.severity_index >= 15
                            ? 'var(--color-danger)'
                            : h.severity_index >= 8
                            ? 'var(--color-warning)'
                            : 'var(--color-success)',
                      }}
                    />
                  </div>
                </div>

                <div className="hotspot-stats-row">
                  <div className="stat-pill">
                    <span className="pill-num">{h.total_complaints}</span>
                    <span className="pill-lbl">{language === 'kn' ? 'ಒಟ್ಟು' : 'Total'}</span>
                  </div>
                  <div className="stat-pill">
                    <span className="pill-num pending-num">{h.pending_complaints}</span>
                    <span className="pill-lbl">{language === 'kn' ? 'ಬಾಕಿ' : 'Pending'}</span>
                  </div>
                  <div className="stat-pill">
                    <span className="pill-num critical-num">{h.critical_count}</span>
                    <span className="pill-lbl">{language === 'kn' ? 'ತುರ್ತು' : 'Critical'}</span>
                  </div>
                </div>

                <div className="hotspot-dept-footer">
                  <span className="dept-label">{t('th_department')}:</span>
                  <span className="dept-val">{deptDisplay}</span>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};
