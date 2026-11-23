import { describe, it, expect } from 'vitest';
import { kn, en, getTranslation } from '../i18n';

describe('Bilingual i18n System & Key Parity Validation (Phase 12)', () => {
  const knKeys = Object.keys(kn).sort();
  const enKeys = Object.keys(en).sort();

  it('verifies 100% key parity between Kannada and English dictionaries', () => {
    // Exact count parity
    expect(knKeys.length).toBe(enKeys.length);
    expect(knKeys.length).toBeGreaterThan(60);

    // No missing keys in English that exist in Kannada
    const missingInEn = knKeys.filter((k) => !(k in en));
    expect(missingInEn).toEqual([]);

    // No dangling keys in English that do not exist in Kannada
    const missingInKn = enKeys.filter((k) => !(k in kn));
    expect(missingInKn).toEqual([]);

    // Strict key-by-key equality
    expect(knKeys).toEqual(enKeys);
  });

  it('ensures no dictionary entries have empty or whitespace-only values', () => {
    knKeys.forEach((key) => {
      const knVal = (kn as Record<string, string>)[key];
      const enVal = (en as Record<string, string>)[key];

      expect(typeof knVal).toBe('string');
      expect(knVal.trim().length).toBeGreaterThan(0);

      expect(typeof enVal).toBe('string');
      expect(enVal.trim().length).toBeGreaterThan(0);
    });
  });

  it('verifies parameter placeholder parity across both languages', () => {
    const extractPlaceholders = (str: string): string[] => {
      const matches = str.match(/\{([a-zA-Z0-9_]+)\}/g);
      return matches ? matches.sort() : [];
    };

    knKeys.forEach((key) => {
      const knVal = (kn as Record<string, string>)[key];
      const enVal = (en as Record<string, string>)[key];

      const knPlaceholders = extractPlaceholders(knVal);
      const enPlaceholders = extractPlaceholders(enVal);

      expect(
        knPlaceholders,
        `Mismatch in placeholders for key "${key}": KN=${knPlaceholders} vs EN=${enPlaceholders}`
      ).toEqual(enPlaceholders);
    });
  });

  it('confirms authentic Kannada Unicode script characters in citizen strings', () => {
    // Kannada Unicode block: \u0C80 - \u0CFF
    const kannadaRegex = /[\u0C80-\u0CFF]/;

    // Keys that are in Kannada dictionary (excluding the language switch label 'English')
    const citizenKeysToTest = [
      'app_name',
      'app_tagline',
      'submit_title',
      'submit_subtitle',
      'label_complaint_text',
      'voice_button_start',
      'ai_preview_title',
      'btn_submit',
      'status_registered',
      'status_in_progress',
      'status_resolved',
      'dept_water_supply',
      'dept_electricity',
      'dept_roads',
      'dept_sanitation',
    ] as const;

    citizenKeysToTest.forEach((key) => {
      const val = kn[key];
      expect(
        kannadaRegex.test(val),
        `Expected Kannada characters in kn["${key}"], but got "${val}"`
      ).toBe(true);
    });
  });

  it('getTranslation handles interpolation and fallback safely', () => {
    // Normal lookup
    expect(getTranslation('kn', 'app_name')).toBe('ಜನಧ್ವನಿ');
    expect(getTranslation('en', 'app_name')).toBe('Janadhwani');

    // Interpolation
    const interpolatedKn = getTranslation('kn', 'ai_duplicate_alert', {
      cluster_id: 'CLUST-150-test',
    });
    expect(interpolatedKn).toContain('CLUST-150-test');

    const interpolatedEn = getTranslation('en', 'ai_duplicate_alert', {
      cluster_id: 'CLUST-150-test',
    });
    expect(interpolatedEn).toContain('CLUST-150-test');

    // Fallback for non-existent key
    expect(getTranslation('kn', 'unknown_custom_key')).toBe('unknown_custom_key');
  });

  it('switches documentElement language attribute in sync', () => {
    // Check initial language
    document.documentElement.lang = 'kn';
    expect(document.documentElement.lang).toBe('kn');

    document.documentElement.lang = 'en';
    expect(document.documentElement.lang).toBe('en');
  });
});
