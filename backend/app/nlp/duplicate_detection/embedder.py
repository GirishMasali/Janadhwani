"""
JANADHWANI Kannada Grievance Sentence Embedder
Provides direct Kannada dense embeddings for semantic duplicate detection.
Supports Multilingual Sentence Transformers (paraphrase-multilingual-MiniLM-L12-v2 / LaBSE)
with an ultra-fast, zero-download TF-IDF Subword Akshara N-Gram Embedder fallback.
"""

import os
import json
from typing import List, Union, Optional
import numpy as np

from backend.app.nlp.preprocessing.pipeline import kannada_pipeline

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
TRAIN_DATA_PATH = os.path.join(BASE_DIR, "data", "train", "train.json")


class SubwordCharTFIDFEmbedder:
    """Lightweight, 100% offline Kannada embedder using subword Akshara n-grams + word n-grams.

    Guarantees reproducible, zero-cold-start dense vector embeddings for semantic matching.
    """

    def __init__(self, max_features: int = 512):
        self.max_features = max_features
        self.vectorizer = None
        self._fit_corpus()

    def _fit_corpus(self):
        from sklearn.feature_extraction.text import TfidfVectorizer

        texts = []
        if os.path.exists(TRAIN_DATA_PATH):
            with open(TRAIN_DATA_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
                texts = [d["text"] for d in data]

        if not texts:
            texts = [
                "ನಮ್ಮ ಬಡಾವಣೆಯಲ್ಲಿ ಕುಡಿಯುವ ನೀರು ಸರಬರಾಜು ಇಲ್ಲ.",
                "ರಸ್ತೆಯಲ್ಲಿ ದೊಡ್ಡ ಗುಂಡಿಗಳು ಬಿದ್ದಿವೆ ವಾಹನ ಸಂಚಾರ ಕಷ್ಟ.",
                "ಬೀದಿ ದೀಪಗಳು ಕೆಟ್ಟುಹೋಗಿವೆ ರಾತ್ರಿ ಕತ್ತಲೆಯಾಗಿದೆ.",
                "ಕಸದ ರಾಶಿ ಬಿದ್ದಿದ್ದು ತ್ಯಾಜ್ಯ ಸಂಗ್ರಹಿಸುತ್ತಿಲ್ಲ.",
                "ವಿದ್ಯುತ್ ಕಡಿತವಾಗಿದ್ದು ಟ್ರಾನ್ಸ್‌ಫಾರ್ಮರ್ ಸುಟ್ಟುಹೋಗಿದೆ."
            ]

        preprocessed = [kannada_pipeline.preprocess(t).normalized_text for t in texts]
        self.vectorizer = TfidfVectorizer(
            analyzer="char_wb",
            ngram_range=(2, 5),
            max_features=self.max_features,
            sublinear_tf=True
        )
        self.vectorizer.fit(preprocessed)

    def embed_text(self, text: str) -> np.ndarray:
        clean = kannada_pipeline.preprocess(text).normalized_text
        vec = self.vectorizer.transform([clean]).toarray()[0].astype(np.float32)
        norm = np.linalg.norm(vec)
        if norm > 0:
            vec = vec / norm
        return vec

    def embed_batch(self, texts: List[str]) -> np.ndarray:
        clean = [kannada_pipeline.preprocess(t).normalized_text for t in texts]
        mat = self.vectorizer.transform(clean).toarray().astype(np.float32)
        norms = np.linalg.norm(mat, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        return mat / norms


class KannadaSentenceEmbedder:
    """High-level sentence embedding engine with dual backend: SentenceTransformers & Subword Char fallback."""

    def __init__(self, model_name: str = "paraphrase-multilingual-MiniLM-L12-v2", allow_download: bool = False):
        self.model_name = model_name
        self.allow_download = allow_download
        self.model = None
        self.backend = "subword_tfidf_fallback"
        self.fallback_embedder = SubwordCharTFIDFEmbedder()
        self._try_init_sentence_transformer()

    def _try_init_sentence_transformer(self):
        try:
            from sentence_transformers import SentenceTransformer
            # If not explicitly allowed to download, use local_files_only to avoid network timeouts
            if not self.allow_download:
                self.model = SentenceTransformer(self.model_name, local_files_only=True)
            else:
                self.model = SentenceTransformer(self.model_name)
            self.backend = f"sentence_transformers_{self.model_name}"
        except Exception:
            self.model = None
            self.backend = "subword_char_tfidf_embedder"

    def embed_text(self, text: str) -> np.ndarray:
        if self.model is not None:
            try:
                vec = self.model.encode(text, convert_to_numpy=True, normalize_embeddings=True)
                return vec.astype(np.float32)
            except Exception:
                pass
        return self.fallback_embedder.embed_text(text)

    def embed_batch(self, texts: List[str]) -> np.ndarray:
        if self.model is not None:
            try:
                mat = self.model.encode(texts, convert_to_numpy=True, normalize_embeddings=True)
                return mat.astype(np.float32)
            except Exception:
                pass
        return self.fallback_embedder.embed_batch(texts)


# Shared global embedder
sentence_embedder = KannadaSentenceEmbedder()
