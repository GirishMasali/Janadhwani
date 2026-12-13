export function parseUtcDate(dateInput: string | Date | undefined | null): Date {
  if (!dateInput) return new Date();
  if (dateInput instanceof Date) return dateInput;
  let str = String(dateInput).trim();
  // If the ISO string does not specify timezone (no 'Z' and no '+' or '-'), append 'Z'
  if (str && !str.endsWith('Z') && !/[+-]\d{2}(:\d{2})?$/.test(str)) {
    str = str.replace(' ', 'T') + 'Z';
  }
  const d = new Date(str);
  return isNaN(d.getTime()) ? new Date(dateInput) : d;
}

export function formatDateTime(
  dateInput: string | Date | undefined | null,
  lang: string = 'en',
  options?: Intl.DateTimeFormatOptions
): string {
  if (!dateInput) return '';
  const d = parseUtcDate(dateInput);
  if (isNaN(d.getTime())) return String(dateInput);

  const defaultOptions: Intl.DateTimeFormatOptions = {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
    hour12: true,
  };

  return d.toLocaleString(lang === 'kn' ? 'kn-IN' : 'en-IN', options || defaultOptions);
}

export function getDepartmentDisplayName(c: any, lang: string = 'en'): string {
  if (!c) return '';
  if (lang === 'kn' && c.department_name_kn) return c.department_name_kn;
  if (lang === 'en' && c.department_name_en) return c.department_name_en;

  const numToCode: Record<string, { en: string; kn: string }> = {
    '1': { en: 'Water Supply (BWSSB)', kn: 'ಜಲಮಂಡಳಿ (BWSSB)' },
    '2': { en: 'Electricity Supply (BESCOM)', kn: 'ವಿದ್ಯುತ್ ಸರಬರಾಜು (BESCOM)' },
    '3': { en: 'Roads & Infrastructure (BBMP)', kn: 'ರಸ್ತೆ ಮತ್ತು ಮೂಲಸೌಕರ್ಯ (BBMP)' },
    '4': { en: 'Sanitation & Solid Waste Management', kn: 'ಘನತ್ಯಾಜ್ಯ ಮತ್ತು ನೈರ್ಮಲ್ಯ' },
    '5': { en: 'Street Lighting', kn: 'ಬೀದಿದೀಪಗಳು' },
    '6': { en: 'Public Transport (BMTC/KSRTC)', kn: 'ಸಾರಿಗೆ ನಿಗಮ (BMTC/KSRTC)' },
    '7': { en: 'Other Civic Matters', kn: 'ಇತರ ನಾಗರಿಕ ಸಮಸ್ಯೆಗಳು' },
    'water_supply': { en: 'Water Supply (BWSSB)', kn: 'ಜಲಮಂಡಳಿ (BWSSB)' },
    'electricity': { en: 'Electricity Supply (BESCOM)', kn: 'ವಿದ್ಯುತ್ ಸರಬರಾಜು (BESCOM)' },
    'roads': { en: 'Roads & Infrastructure (BBMP)', kn: 'ರಸ್ತೆ ಮತ್ತು ಮೂಲಸೌಕರ್ಯ (BBMP)' },
    'sanitation': { en: 'Sanitation & Solid Waste Management', kn: 'ಘನತ್ಯಾಜ್ಯ ಮತ್ತು ನೈರ್ಮಲ್ಯ' },
    'street_lights': { en: 'Street Lighting', kn: 'ಬೀದಿದೀಪಗಳು' },
    'public_transport': { en: 'Public Transport (BMTC/KSRTC)', kn: 'ಸಾರಿಗೆ ನಿಗಮ (BMTC/KSRTC)' },
    'other': { en: 'Other Civic Matters', kn: 'ಇತರ ನಾಗರಿಕ ಸಮಸ್ಯೆಗಳು' },
  };

  const key = String(c.department_code || c.department_id || '');
  if (numToCode[key]) {
    return lang === 'kn' ? numToCode[key].kn : numToCode[key].en;
  }
  return c.department_name_en || c.department_name_kn || (lang === 'kn' ? 'ಸಾರ್ವಜನಿಕ ಸೇವೆಗಳು' : 'Civic Services');
}

export function getStatusDisplayName(status?: string | null, lang: string = 'en'): string {
  if (!status) return '';
  const s = status.toLowerCase();
  if (s === 'submitted' || s === 'registered') {
    return lang === 'kn' ? 'ದಾಖಲಾಗಿದೆ' : 'Registered';
  }
  if (s === 'acknowledged') {
    return lang === 'kn' ? 'ಸ್ವೀಕರಿಸಲಾಗಿದೆ' : 'Acknowledged';
  }
  if (s === 'in_progress') {
    return lang === 'kn' ? 'ಪರಿಶೀಲನೆಯಲ್ಲಿದೆ' : 'Under Review';
  }
  if (s === 'escalated') {
    return lang === 'kn' ? 'ಉನ್ನತೀಕರಿಸಲಾಗಿದೆ' : 'Escalated';
  }
  if (s === 'resolved') {
    return lang === 'kn' ? 'ಪರಿಹರಿಸಲಾಗಿದೆ' : 'Resolved';
  }
  if (s === 'closed') {
    return lang === 'kn' ? 'ಮುಕ್ತಾಯಗೊಂಡಿದೆ' : 'Closed';
  }
  if (s === 'rejected') {
    return lang === 'kn' ? 'ತಿರಸ್ಕರಿಸಲಾಗಿದೆ' : 'Rejected';
  }
  return status;
}
