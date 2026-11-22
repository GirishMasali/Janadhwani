from dataclasses import dataclass, field
from typing import List, Optional

from backend.app.nlp.preprocessing.normalize import (
    normalize_kannada_text,
    normalize_unicode,
    normalize_whitespace,
)
from backend.app.nlp.preprocessing.stopwords import filter_stopwords
from backend.app.nlp.preprocessing.tokenizer import KannadaTokenizer

PREPROCESSING_VERSION = "v1.0.0"


@dataclass
class PreprocessedOutput:
    """Structured container holding all stages of Kannada text preprocessing."""
    original_text: str
    normalized_text: str
    tokens: List[str]
    tokens_filtered: List[str]
    sentences: List[str]
    char_count: int
    word_count: int
    preprocessing_version: str = PREPROCESSING_VERSION

    def as_dict(self) -> dict:
        return {
            "original_text": self.original_text,
            "normalized_text": self.normalized_text,
            "tokens": self.tokens,
            "tokens_filtered": self.tokens_filtered,
            "sentences": self.sentences,
            "char_count": self.char_count,
            "word_count": self.word_count,
            "preprocessing_version": self.preprocessing_version,
        }


class KannadaPreprocessingPipeline:
    """End-to-end preprocessing pipeline for Kannada public grievances.

    Ensures that original citizen grievance text is preserved verbatim for storage,
    while generating standardized representations and token streams for ML/NLP models.
    """

    def __init__(self, version: str = PREPROCESSING_VERSION):
        self.version = version
        self.tokenizer = KannadaTokenizer()

    @staticmethod
    def storage_clean(text: str) -> str:
        """Light storage cleaning: preserves original text verbatim while ensuring Unicode NFC

        and removing accidental outer whitespace.
        """
        if not text:
            return ""
        return normalize_unicode(text).strip()

    def preprocess(
        self,
        text: str,
        normalize_digits: bool = True,
        collapse_repeats: bool = True,
        preserve_negations: bool = True
    ) -> PreprocessedOutput:
        """Executes full normalization, tokenization, sentence splitting, and stopword curation."""
        original = text or ""
        normalized = normalize_kannada_text(
            original,
            normalize_digits=normalize_digits,
            collapse_repeats=collapse_repeats,
            clean_punct=False
        )

        sentences = self.tokenizer.tokenize_sentences(normalized)
        tokens = self.tokenizer.tokenize_words(normalized)
        tokens_filtered = filter_stopwords(tokens, preserve_negations=preserve_negations)

        return PreprocessedOutput(
            original_text=original,
            normalized_text=normalized,
            tokens=tokens,
            tokens_filtered=tokens_filtered,
            sentences=sentences,
            char_count=len(normalized),
            word_count=len(tokens),
            preprocessing_version=self.version
        )

    def get_model_input_text(self, text: str, filter_stops: bool = False) -> str:
        """Returns clean space-joined text ready for vectorization or embedding generation."""
        res = self.preprocess(text)
        if filter_stops:
            return " ".join(res.tokens_filtered)
        return res.normalized_text


# Global pipeline instance
kannada_pipeline = KannadaPreprocessingPipeline()


def kannada_text_preprocessor(text: str) -> str:
    """Top-level picklable preprocessor function for scikit-learn TF-IDF vectorizers."""
    return kannada_pipeline.get_model_input_text(text, filter_stops=False)

