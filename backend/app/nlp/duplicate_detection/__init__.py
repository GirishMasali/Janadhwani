from backend.app.nlp.duplicate_detection.embedder import sentence_embedder, KannadaSentenceEmbedder
from backend.app.nlp.duplicate_detection.matcher import SemanticDuplicateMatcher, compute_cosine_similarity
from backend.app.nlp.duplicate_detection.clustering import IncrementalClusterManager
from backend.app.nlp.duplicate_detection.service import duplicate_service, DuplicateDetectionService

__all__ = [
    "sentence_embedder",
    "KannadaSentenceEmbedder",
    "SemanticDuplicateMatcher",
    "compute_cosine_similarity",
    "IncrementalClusterManager",
    "duplicate_service",
    "DuplicateDetectionService",
]
