"""
JANADHWANI Kannada Extractive Summarizer
Implements graph-based TextRank summarization customized for Kannada civic grievances.
Extracts the core problem and citizen impact sentences without abstractive hallucination.
"""

import re
from typing import List, Optional, Tuple
import numpy as np

from backend.app.nlp.preprocessing.pipeline import kannada_pipeline

# Grievance salience keywords in Kannada (boosts informative ranking)
CORE_GRIEVANCE_KEYWORDS = re.compile(
    r"ಸರಬರಾಜು|ಕುಡಿಯುವ ನೀರು|ಪೈಪ್|ಸೋರಿಕೆ|ಕಲುಷಿತ|ವಿದ್ಯುತ್|ಕರೆಂಟ್|ಕಡಿತ|ಟ್ರಾನ್ಸ್‌ಫಾರ್ಮರ್|ಗುಂಡಿ|ರಸ್ತೆ|ಹಾಳಾಗಿದೆ|"
    r"ಕಸದ ರಾಶಿ|ತ್ಯಾಜ್ಯ|ಚರಂಡಿ|ಒಳಚರಂಡಿ|ಬೀದಿ ದೀಪ|ಸ್ಟ್ರೀಟ್ ಲೈಟ್|ಬಸ್ಸು|ವಿಳಂಬ|ಸಮಸ್ಯೆ|ದುರಸ್ತಿ|ಕೆಟ್ಟುಹೋಗಿದೆ"
)

IMPACT_URGENCY_KEYWORDS = re.compile(
    r"ದಿನಗಳಿಂದ|ವಾರದಿಂದ|ತಿಂಗಳಿಂದ|ಅಪಘಾತ|ಅಪಾಯ|ಜೀವಭಯ|ಸಂಚಾರ ಬಂದ್|ಕತ್ತಲು|ದುರ್ನಾತ|ಶಾಲೆಗೆ|ಆಸ್ಪತ್ರೆಗೆ|ತೊಂದರೆ"
)


class KannadaExtractiveSummarizer:
    """Graph-based TextRank extractive summarizer tuned for Kannada syntactic structures."""

    def __init__(self, damping: float = 0.85, max_iter: int = 50, tol: float = 1e-4):
        self.damping = damping
        self.max_iter = max_iter
        self.tol = tol

    def _sentence_similarity(self, tokens_a: List[str], tokens_b: List[str]) -> float:
        """Computes normalized subword/word overlap between two Kannada token lists."""
        set_a = set(tokens_a)
        set_b = set(tokens_b)
        if not set_a or not set_b:
            return 0.0

        intersection = len(set_a.intersection(set_b))
        # Logarithmic normalization to reduce bias towards very long sentences
        denom = np.log10(len(set_a) + 1) + np.log10(len(set_b) + 1)
        if denom <= 0:
            return 0.0
        return float(intersection / denom)

    def _build_similarity_matrix(self, tokenized_sentences: List[List[str]], raw_sentences: List[str]) -> np.ndarray:
        n = len(raw_sentences)
        sim_matrix = np.zeros((n, n), dtype=np.float32)

        for i in range(n):
            for j in range(i + 1, n):
                sim = self._sentence_similarity(tokenized_sentences[i], tokenized_sentences[j])

                # Domain prior bonus: boost sentences containing core civic problem & impact terms
                sent_i_text = raw_sentences[i]
                sent_j_text = raw_sentences[j]
                if CORE_GRIEVANCE_KEYWORDS.search(sent_i_text) and CORE_GRIEVANCE_KEYWORDS.search(sent_j_text):
                    sim += 0.15
                if IMPACT_URGENCY_KEYWORDS.search(sent_i_text) or IMPACT_URGENCY_KEYWORDS.search(sent_j_text):
                    sim += 0.10

                sim_matrix[i, j] = sim
                sim_matrix[j, i] = sim

        # Normalize rows to form transition matrix
        row_sums = sim_matrix.sum(axis=1, keepdims=True)
        row_sums[row_sums == 0] = 1.0
        return sim_matrix / row_sums

    def summarize(self, text: str, target_sentences: int = 2) -> Optional[str]:
        """Summarizes Kannada grievance text.

        Returns None if text is short (<= 1 sentence or <= 18 words) to avoid artificial bloating.
        """
        clean_text = kannada_pipeline.storage_clean(text)
        sentences = kannada_pipeline.tokenizer.tokenize_sentences(clean_text)

        # Filter empty or trivial fragments
        sentences = [s.strip() for s in sentences if len(s.strip()) > 5]

        # Short complaint handling: do not summarize 1-sentence or short text
        total_words = len(clean_text.split())
        if len(sentences) <= 1 or total_words <= 18:
            return None

        # Preprocess each sentence for token comparison
        tokenized_sentences = []
        for s in sentences:
            prep = kannada_pipeline.preprocess(s)
            tokenized_sentences.append(prep.tokens_filtered)

        n = len(sentences)
        if n <= target_sentences:
            return " ".join(sentences)

        # Build similarity graph & PageRank
        transition_matrix = self._build_similarity_matrix(tokenized_sentences, sentences)
        scores = np.ones(n, dtype=np.float32) / n

        for _ in range(self.max_iter):
            next_scores = (1 - self.damping) / n + self.damping * transition_matrix.T.dot(scores)
            if np.linalg.norm(next_scores - scores) < self.tol:
                break
            scores = next_scores

        # Rank sentences and pick top ones preserving original narrative order
        ranked_indices = np.argsort(scores)[::-1]
        selected_indices = sorted(ranked_indices[:target_sentences])

        summary_sentences = [sentences[idx] for idx in selected_indices]
        return " ".join(summary_sentences)


# Singleton instance
kannada_summarizer = KannadaExtractiveSummarizer()
