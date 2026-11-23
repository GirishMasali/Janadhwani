import React from 'react';
import { useLanguage } from '../../i18n/LanguageContext';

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

  // Default sample hotspots for display/offline fallback
  const sampleHotspots: WardHotspot[] = hotspots && hotspots.length > 0 ? hotspots : [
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
    {
      ward: 'Ward 174 - HSR Layout',
      ward_kn: 'ವಾರ್ಡ್ ೧೭೪ - ಎಚ್‌ಎಸ್‌ಆರ್ ಲೇಔಟ್',
      area: 'HSR Layout 27th Main',
      total_complaints: 9,
      pending_complaints: 4,
      resolved_complaints: 5,
      critical_count: 1,
      high_count: 4,
      severity_index: 18.0,
      top_department: 'roads',
      top_department_kn: 'ರಸ್ತೆ ಮತ್ತು ಮೂಲಸೌಕರ್ಯ (BBMP)',
      is_chronic: true,
      latitude: 12.9121,
      longitude: 77.6446,
    },
    {
      ward: 'Ward 149 - Varthur',
      ward_kn: 'ವಾರ್ಡ್ ೧೪೯ - ವರ್ತೂರು',
      area: 'Varthur Main Road',
      total_complaints: 7,
      pending_complaints: 3,
      resolved_complaints: 4,
      critical_count: 2,
      high_count: 2,
      severity_index: 16.0,
      top_department: 'electricity',
      top_department_kn: 'ವಿದ್ಯುತ್ (BESCOM)',
      is_chronic: true,
      latitude: 12.9389,
      longitude: 77.7410,
    },
    {
      ward: 'Ward 112 - Domlur',
      ward_kn: 'ವಾರ್ಡ್ ೧೧೨ - ದೊಮ್ಮಲೂರು',
      area: 'Domlur Flyover',
      total_complaints: 5,
      pending_complaints: 2,
      resolved_complaints: 3,
      critical_count: 0,
      high_count: 2,
      severity_index: 8.0,
      top_department: 'sanitation',
      top_department_kn: 'ಘನತ್ಯಾಜ್ಯ ಮತ್ತು ನೈರ್ಮಲ್ಯ',
      is_chronic: false,
      latitude: 12.9609,
      longitude: 77.6387,
    },
  ];

  return (
    <div className="location-hotspots-container" data-testid="location-hotspots-view">
      <div className="hotspots-header-banner">
        <div>
          <h3 className="hotspots-title">📍 {t('hotspots_title')}</h3>
          <p className="hotspots-subtitle">{t('hotspots_subtitle')}</p>
        </div>
        <div className="hotspots-stat-summary">
          <span className="chronic-counter">
            {sampleHotspots.filter((h) => h.is_chronic).length}
          </span>
          <span className="chronic-label">Chronic Hotspots</span>
        </div>
      </div>

      <div className="hotspots-grid">
        {sampleHotspots.map((h, idx) => {
          const wardDisplayName = language === 'kn' ? h.ward_kn || h.ward : h.ward;
          const deptDisplayName = language === 'kn' ? h.top_department_kn || h.top_department : h.top_department;

          return (
            <div
              key={idx}
              className={`hotspot-card ${h.is_chronic ? 'hotspot-chronic' : ''}`}
              data-testid={`hotspot-card-${idx}`}
            >
              <div className="hotspot-card-top">
                <span className="hotspot-rank">#{idx + 1}</span>
                <span className="hotspot-ward-badge">{wardDisplayName}</span>
                {h.is_chronic && (
                  <span className="chronic-tag" data-testid="chronic-tag">
                    🚨 {t('chronic_badge')}
                  </span>
                )}
              </div>

              <h4 className="hotspot-area-name">{h.area}</h4>
              <p className="hotspot-coords">
                Lat: {h.latitude?.toFixed(4)}, Lon: {h.longitude?.toFixed(4)}
              </p>

              <div className="severity-meter-box">
                <div className="severity-meter-header">
                  <span className="severity-label">{t('th_severity_index')}:</span>
                  <span className="severity-val">{h.severity_index}</span>
                </div>
                <div className="severity-track">
                  <div
                    className="severity-bar"
                    style={{
                      width: `${Math.min(h.severity_index * 3.3, 100)}%`,
                      backgroundColor: h.is_chronic ? '#ef4444' : '#f59e0b',
                    }}
                  />
                </div>
              </div>

              <div className="hotspot-stats-row">
                <div className="stat-pill">
                  <span className="pill-num">{h.total_complaints}</span>
                  <span className="pill-lbl">Total</span>
                </div>
                <div className="stat-pill">
                  <span className="pill-num pending-num">{h.pending_complaints}</span>
                  <span className="pill-lbl">Pending</span>
                </div>
                <div className="stat-pill">
                  <span className="pill-num critical-num">{h.critical_count}</span>
                  <span className="pill-lbl">Critical</span>
                </div>
              </div>

              <div className="hotspot-dept-footer">
                <span className="dept-label">Top Department:</span>
                <span className="dept-val">{deptDisplayName}</span>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
