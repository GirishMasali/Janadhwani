"""
JANADHWANI Semantic Duplicate Matcher
Computes cosine similarity, applies location/ward proximity weighting, and identifies candidates.
"""

from typing import Dict, List, Any, Optional, Tuple
import numpy as np


def compute_cosine_similarity(vec1: np.ndarray, vec2: np.ndarray) -> float:
    """Computes cosine similarity between two L2-normalized vectors."""
    dot = float(np.dot(vec1, vec2))
    return max(0.0, min(1.0, dot))


def compute_location_adjusted_similarity(
    semantic_sim: float,
    ward_a: Optional[str] = None,
    ward_b: Optional[str] = None,
    area_a: Optional[str] = None,
    area_b: Optional[str] = None,
    department_a: Optional[str] = None,
    department_b: Optional[str] = None,
    category_a: Optional[str] = None,
    category_b: Optional[str] = None
) -> Tuple[float, Dict[str, Any]]:
    """Calculates composite municipal similarity incorporating semantic, spatial, and departmental signals.

    - Exact same ward & area: +0.05 bonus (highly localized civic issue)
    - Same category: +0.05 bonus
    - Different category: -0.20 penalty (different issue type)
    - Different department: -0.30 penalty (hard boundary, e.g. water vs street light)
    """
    adjusted_sim = semantic_sim
    adjustments = {
        "raw_semantic_similarity": round(semantic_sim, 4),
        "department_match": True,
        "category_match": True,
        "location_match": False
    }

    # Department cross-check
    if department_a and department_b and str(department_a).strip().lower() != str(department_b).strip().lower():
        adjusted_sim = max(0.0, adjusted_sim - 0.30)
        adjustments["department_match"] = False

    # Category cross-check
    if category_a and category_b:
        if str(category_a).strip().lower() == str(category_b).strip().lower():
            adjusted_sim = min(1.0, adjusted_sim + 0.05)
            adjustments["category_match"] = True
        else:
            adjusted_sim = max(0.0, adjusted_sim - 0.20)
            adjustments["category_match"] = False

    # Location / Ward proximity bonus
    if ward_a and ward_b and str(ward_a).strip().lower() == str(ward_b).strip().lower():
        adjusted_sim = min(1.0, adjusted_sim + 0.05)
        adjustments["location_match"] = True
    elif area_a and area_b and str(area_a).strip().lower() == str(area_b).strip().lower():
        adjusted_sim = min(1.0, adjusted_sim + 0.03)
        adjustments["location_match"] = True

    adjustments["adjusted_similarity"] = round(adjusted_sim, 4)
    return round(adjusted_sim, 4), adjustments


class SemanticDuplicateMatcher:
    """Manages in-memory candidate matching against existing registered complaint vectors."""

    def __init__(self, default_threshold: float = 0.82):
        self.default_threshold = default_threshold
        self.complaint_ids: List[str] = []
        self.embeddings: Optional[np.ndarray] = None
        self.metadata: Dict[str, Dict[str, Any]] = {}

    def index_complaint(
        self,
        complaint_id: str,
        embedding: np.ndarray,
        text: str,
        department: Optional[str] = None,
        ward: Optional[str] = None,
        area: Optional[str] = None,
        cluster_id: Optional[str] = None
    ):
        """Indexes a complaint vector for fast cosine candidate search."""
        if complaint_id in self.metadata:
            return

        self.complaint_ids.append(complaint_id)
        self.metadata[complaint_id] = {
            "text": text,
            "department": department,
            "ward": ward,
            "area": area,
            "cluster_id": cluster_id
        }

        vec = embedding.reshape(1, -1)
        if self.embeddings is None:
            self.embeddings = vec
        else:
            self.embeddings = np.vstack([self.embeddings, vec])

    def find_matches(
        self,
        query_embedding: np.ndarray,
        threshold: Optional[float] = None,
        department: Optional[str] = None,
        ward: Optional[str] = None,
        area: Optional[str] = None,
        top_k: int = 5,
        exclude_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Finds candidate duplicate complaints exceeding the similarity threshold."""
        thresh = threshold if threshold is not None else self.default_threshold
        if self.embeddings is None or len(self.complaint_ids) == 0:
            return []

        # Cosine similarity against all indexed vectors
        sims = np.dot(self.embeddings, query_embedding)

        candidates = []
        for idx, raw_sim in enumerate(sims):
            cid = self.complaint_ids[idx]
            if exclude_id and cid == exclude_id:
                continue

            meta = self.metadata.get(cid, {})
            adjusted_sim, adj_info = compute_location_adjusted_similarity(
                semantic_sim=float(raw_sim),
                ward_a=ward,
                ward_b=meta.get("ward"),
                area_a=area,
                area_b=meta.get("area"),
                department_a=department,
                department_b=meta.get("department")
            )

            if adjusted_sim >= thresh:
                candidates.append({
                    "complaint_id": cid,
                    "similarity_score": adjusted_sim,
                    "raw_semantic_similarity": adj_info["raw_semantic_similarity"],
                    "cluster_id": meta.get("cluster_id"),
                    "department": meta.get("department"),
                    "ward": meta.get("ward"),
                    "matched_text": meta.get("text")
                })

        # Sort descending by similarity
        candidates.sort(key=lambda x: x["similarity_score"], reverse=True)
        return candidates[:top_k]
