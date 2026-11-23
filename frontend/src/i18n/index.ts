import { kn } from './kn';
import { en } from './en';
import { Language } from '../types';

export { kn } from './kn';
export { en } from './en';
export { LanguageProvider, useLanguage } from './LanguageContext';
export type { TranslationKey } from './LanguageContext';

export const dictionaries = { kn, en };

/**
 * Pure translation lookup function with parameter interpolation and fallback.
 */
export function getTranslation(
  lang: Language,
  key: keyof typeof kn | string,
  params?: Record<string, string | number>
): string {
  const dict = lang === 'kn' ? kn : en;
  const fallbackDict = lang === 'kn' ? en : kn;

  const raw = (dict as Record<string, string>)[key] || (fallbackDict as Record<string, string>)[key] || key;
  let text = String(raw);

  if (params) {
    Object.entries(params).forEach(([paramKey, paramVal]) => {
      text = text.replace(new RegExp(`\\{${paramKey}\\}`, 'g'), String(paramVal));
    });
  }

  return text;
}
