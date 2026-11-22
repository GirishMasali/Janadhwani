import re
from typing import List

# Sentence split regex: handles period, exclamation, question mark, danda, and double danda
SENTENCE_SPLIT_REGEX = re.compile(r'(?<=[.!?\u0964\u0965])\s+|\n+')

# Word tokenization regex: captures Kannada words (including Aksharas with ZWNJ/ZWJ), alphanumeric words, and hyphenated compound terms
# Kannada Unicode range: \u0C80-\u0CFF, plus \u200C (ZWNJ) and \u200D (ZWJ)
WORD_TOKEN_REGEX = re.compile(r'[\u0C80-\u0CFFA-Za-z0-9\u200C\u200D]+(?:-[\u0C80-\u0CFFA-Za-z0-9\u200C\u200D]+)*')


class KannadaTokenizer:
    """Tokenizer tailored for Kannada script and bilingual alphanumeric civic text."""

    @staticmethod
    def tokenize_sentences(text: str) -> List[str]:
        """Splits a Kannada text passage into distinct sentences.

        Delimiters: '.', '!', '?', Indic danda '\\u0964', double danda '\\u0965', and newlines.
        """
        if not text:
            return []

        # Replace consecutive terminators and split
        raw_sentences = SENTENCE_SPLIT_REGEX.split(text.strip())
        sentences = []
        for s in raw_sentences:
            cleaned = s.strip(" \t\n\r.!?\u0964\u0965")
            if cleaned:
                sentences.append(cleaned)
        return sentences

    @staticmethod
    def tokenize_words(text: str) -> List[str]:
        """Extracts word tokens from Kannada text while preserving Aksharas and compound terms."""
        if not text:
            return []

        tokens = WORD_TOKEN_REGEX.findall(text)
        return [t for t in tokens if t.strip()]

    def __call__(self, text: str) -> List[str]:
        """Convenience callable invoking word tokenization."""
        return self.tokenize_words(text)
