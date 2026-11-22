import React from 'react';
import { useLanguage } from '../i18n/LanguageContext';

export const Footer: React.FC = () => {
  const { language } = useLanguage();

  return (
    <footer className="civic-footer">
      <div className="container footer-content">
        <div className="footer-col">
          <h3 className="footer-heading">ಜನಧ್ವನಿ - Janadhwani</h3>
          <p className="footer-text">
            {language === 'kn'
              ? 'ಕರ್ನಾಟಕದ ನಾಗರಿಕರ ಕುಂದುಕೊರತೆಗಳ ಶೀಘ್ರ ಪರಿಹಾರಕ್ಕಾಗಿ ವಿನ್ಯಾಸಗೊಳಿಸಲಾದ ಸುಧಾರಿತ ಕೃತಕ ಬುದ್ಧಿಮತ್ತೆ ತಂತ್ರಜ್ಞಾನ ಆಧಾರಿತ ವ್ಯವಸ್ಥೆ.'
              : 'Advanced Kannada Natural Language Processing & Machine Learning platform for civic grievance intelligence.'}
          </p>
        </div>

        <div className="footer-col">
          <h3 className="footer-heading">
            {language === 'kn' ? 'ತುರ್ತು ಸಹಾಯವಾಣಿಗಳು' : 'Civic Helplines'}
          </h3>
          <ul className="helpline-list">
            <li><strong>BBMP:</strong> 1533</li>
            <li><strong>BESCOM:</strong> 1912</li>
            <li><strong>BWSSB:</strong> 1916</li>
            <li><strong>Emergency:</strong> 112</li>
          </ul>
        </div>

        <div className="footer-col">
          <h3 className="footer-heading">
            {language === 'kn' ? 'ಮಾಹಿತಿ ಮತ್ತು ಭದ್ರತೆ' : 'Privacy & Security'}
          </h3>
          <p className="footer-subtext">
            {language === 'kn'
              ? 'ಖಾಸಗಿತನ ಸಂರಕ್ಷಣೆ: ಯಾವುದೇ ಅಪ್ರಸ್ತುತ ಸೂಕ್ಷ್ಮ ವೈಯಕ್ತಿಕ ಮಾಹಿತಿಯನ್ನು ಸಂಗ್ರಹಿಸಲಾಗುವುದಿಲ್ಲ.'
              : 'Citizen privacy protected. No sensitive personal credentials stored.'}
          </p>
          <div className="academic-badge">Final-Year B.E. CSE Project (2026)</div>
        </div>
      </div>
      <div className="footer-bottom">
        <div className="container footer-bottom-container">
          <p>© 2026 JANADHWANI. Built for Karnataka Municipal Administration.</p>
          <p className="footer-version">Release v1.0.0 (Phase 10)</p>
        </div>
      </div>
    </footer>
  );
};
