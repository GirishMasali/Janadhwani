"""
JANADHWANI Semantic Duplicate Detection Service
End-to-end service combining Sentence Embedding, Cosine Similarity Matcher, and Cluster Manager.
"""

from typing import Dict, List, Any, Optional
import numpy as np

from backend.app.schemas.complaint import DuplicateInfoStub
from backend.app.nlp.duplicate_detection.embedder import sentence_embedder, KannadaSentenceEmbedder
from backend.app.nlp.duplicate_detection.matcher import SemanticDuplicateMatcher
from backend.app.nlp.duplicate_detection.clustering import IncrementalClusterManager


class DuplicateDetectionService:
    """Production service for real-time grievance deduplication and clustering."""

    def __init__(self, threshold: float = 0.82):
        self.threshold = threshold
        self.embedder = sentence_embedder
        self.matcher = SemanticDuplicateMatcher(default_threshold=threshold)
        self.cluster_manager = IncrementalClusterManager()

    def find_duplicates(
        self,
        complaint_text: str,
        complaint_id: Optional[str] = None,
        department: Optional[str] = None,
        ward: Optional[str] = None,
        area: Optional[str] = None,
        threshold: Optional[float] = None
    ) -> DuplicateInfoStub:
        """Evaluates whether the given complaint is a semantic duplicate of an existing complaint."""
        thresh = threshold if threshold is not None else self.threshold

        # Compute direct Kannada embedding
        vec = self.embedder.embed_text(complaint_text)

        # Find matching candidates
        matches = self.matcher.find_matches(
            query_embedding=vec,
            threshold=thresh,
            department=department,
            ward=ward,
            area=area,
            exclude_id=complaint_id
        )

        is_dup = len(matches) > 0
        top_match = matches[0] if is_dup else None
        top_score = top_match["similarity_score"] if top_match else 0.0

        # Cluster assignment
        assigned_cluster_id = None
        if is_dup:
            existing_cluster = top_match.get("cluster_id")
            if existing_cluster:
                assigned_cluster_id = existing_cluster
                if complaint_id:
                    self.cluster_manager.add_to_cluster(existing_cluster, complaint_id, vec)
            else:
                if complaint_id:
                    assigned_cluster_id = self.cluster_manager.create_cluster(
                        primary_complaint_id=top_match["complaint_id"],
                        department=department,
                        ward=ward,
                        centroid_vector=vec
                    )
                    self.cluster_manager.add_to_cluster(assigned_cluster_id, complaint_id, vec)
                    # Update matched complaint's cluster
                    if top_match["complaint_id"] in self.matcher.metadata:
                        self.matcher.metadata[top_match["complaint_id"]]["cluster_id"] = assigned_cluster_id

        similar_ids = [m["complaint_id"] for m in matches]
        status_label = "Duplicate detected." if is_dup else "Unique complaint."

        return DuplicateInfoStub(
            is_duplicate=is_dup,
            duplicate_status=status_label,
            confidence_score=round(top_score, 4),
            similar_complaint_ids=similar_ids,
            cluster_id=assigned_cluster_id
        )

    def register_complaint(
        self,
        complaint_id: str,
        complaint_text: str,
        department: Optional[str] = None,
        ward: Optional[str] = None,
        area: Optional[str] = None
    ) -> DuplicateInfoStub:
        """Registers a complaint into the index and checks for duplicates."""
        dup_info = self.find_duplicates(
            complaint_text=complaint_text,
            complaint_id=complaint_id,
            department=department,
            ward=ward,
            area=area
        )

        vec = self.embedder.embed_text(complaint_text)
        self.matcher.index_complaint(
            complaint_id=complaint_id,
            embedding=vec,
            text=complaint_text,
            department=department,
            ward=ward,
            area=area,
            cluster_id=dup_info.cluster_id
        )

        return dup_info


# Shared singleton service instance
duplicate_service = DuplicateDetectionService()
