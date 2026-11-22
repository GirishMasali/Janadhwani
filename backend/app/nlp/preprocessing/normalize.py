import re
import unicodedata
from typing import Optional

# Kannada Unicode block: U+0C80 - U+0CFF
KANNADA_DIGIT_MAP = {
    '೦': '0', '೧': '1', '೨': '2', '೩': '3', '೪': '4',
    '೫': '5', '೬': '6', '೭': '7', '೮': '8', '೯': '9'
}

# Common English & Indic punctuation to standardize
PUNCTUATION_REGEX = re.compile(r'[\u0964\u0965\u0021-\u002F\u003A-\u0040\u005B-\u0060\u007B-\u007E\u2018\u2019\u201C\u201D\u2013\u2014]')

# Repeated character regex (3 or more consecutive identical characters)
REPEATED_CHARS_REGEX = re.compile(r'(.)\1{2,}', re.DOTALL)


def normalize_unicode(text: str) -> str:
    """Normalizes text to Unicode NFC form."""
    return unicodedata.normalize("NFC", text)


def normalize_zero_width_chars(text: str) -> str:
    """Handles Zero-Width Joiner (ZWJ \\u200D) and Zero-Width Non-Joiner (ZWNJ \\u200C).

    In Kannada:
    - ZWJ is used in specific typographic ligatures (consonant + virama + ZWJ).
    - ZWNJ is used to prevent ligature formation (consonant + virama + ZWNJ).
    Orphaned or repetitive ZWJ/ZWNJ characters not adjacent to a virama (halant \\u0CCD) are removed.
    """
    # Replace repetitive ZWJ/ZWNJ
    text = re.sub(r'[\u200C\u200D]{2,}', '\u200C', text)
    # Remove leading or trailing zero-width characters
    text = re.sub(r'^[\u200C\u200D]+|[\u200C\u200D]+$', '', text)
    # Remove zero-width characters not preceded by a Kannada halant (virama \u0CCD)
    text = re.sub(r'(?<!\u0CCD)[\u200C\u200D]', '', text)
    return text


def normalize_kannada_digits(text: str) -> str:
    """Standardizes Kannada numerals (೦-೯) to standard ASCII Arabic numerals (0-9)."""
    for kn_digit, ascii_digit in KANNADA_DIGIT_MAP.items():
        text = text.replace(kn_digit, ascii_digit)
    return text


def normalize_repeated_characters(text: str) -> str:
    """Collapses 3 or more consecutive identical characters or Akshara clusters to at most 2.

    E.g., 'ಬಹಳಾಾಾಾ' -> 'ಬಹಳಾಾ', 'ನೀರು ಬರುತ್ತಿಲ್ಲಲ್ಲಲ್ಲ' -> 'ನೀರು ಬರುತ್ತಿಲ್ಲಲ್ಲ'.
    """
    return re.sub(r'(.{1,3}?)\1{2,}', r'\1\1', text)


def normalize_whitespace(text: str) -> str:
    """Replaces multiple whitespace characters, tabs, and newlines with a single space."""
    return re.sub(r'\s+', ' ', text).strip()


def clean_punctuation(text: str, preserve_sentence_delimiters: bool = False) -> str:
    """Removes or normalizes punctuation while optionally preserving sentence terminators (., ?, !)."""
    if preserve_sentence_delimiters:
        # Keep . ? ! and Kannada danda \u0964
        cleaned = re.sub(r'[\u0965\u0022-\u002E\u002F\u003A-\u003E\u0040\u005B-\u0060\u007B-\u007E\u2018\u2019\u201C\u201D\u2013\u2014]', ' ', text)
        return normalize_whitespace(cleaned)
    else:
        cleaned = PUNCTUATION_REGEX.sub(' ', text)
        return normalize_whitespace(cleaned)


def normalize_kannada_text(
    text: str,
    normalize_digits: bool = True,
    collapse_repeats: bool = True,
    clean_punct: bool = False
) -> str:
    """Full normalization pipeline for Kannada text.

    Steps:
    1. Unicode NFC normalization
    2. Zero-width character sanitation (ZWJ / ZWNJ)
    3. Numeral standardization (optional)
    4. Repeated character collapse (optional)
    5. Punctuation cleaning (optional)
    6. Whitespace normalization
    """
    if not text:
        return ""

    text = normalize_unicode(text)
    text = normalize_zero_width_chars(text)

    if normalize_digits:
        text = normalize_kannada_digits(text)

    if collapse_repeats:
        text = normalize_repeated_characters(text)

    if clean_punct:
        text = clean_punctuation(text)

    text = normalize_whitespace(text)
    return text
