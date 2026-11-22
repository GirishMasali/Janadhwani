"""
JANADHWANI Incremental Cluster Manager
Groups semantic duplicate complaints into municipal issue clusters for batch resolution.
"""

import uuid
from typing import Dict, List, Any, Optional
import numpy as np


class IncrementalClusterManager:
    """Manages complaint issue clusters with centroid tracking and representative naming."""

    def __init__(self):
        self.clusters: Dict[str, Dict[str, Any]] = {}

    def create_cluster(
        self,
        primary_complaint_id: str,
        department: Optional[str] = None,
        ward: Optional[str] = None,
        centroid_vector: Optional[np.ndarray] = None
    ) -> str:
        """Creates a new municipal complaint cluster."""
        dept_str = department if department else "general"
        ward_str = f"ward_{ward}" if ward else "citywide"
        cluster_id = f"CLUST-{dept_str}-{ward_str}-{uuid.uuid4().hex[:6].upper()}"

        self.clusters[cluster_id] = {
            "cluster_id": cluster_id,
            "department": department,
            "ward": ward,
            "complaint_ids": [primary_complaint_id],
            "primary_complaint_id": primary_complaint_id,
            "centroid": centroid_vector,
            "count": 1
        }
        return cluster_id

    def add_to_cluster(self, cluster_id: str, complaint_id: str, vector: Optional[np.ndarray] = None):
        """Attaches a duplicate complaint to an existing cluster and updates centroid."""
        if cluster_id not in self.clusters:
            return

        c = self.clusters[cluster_id]
        if complaint_id not in c["complaint_ids"]:
            c["complaint_ids"].append(complaint_id)
            c["count"] += 1

            # Update centroid
            if vector is not None and c["centroid"] is not None:
                updated = (c["centroid"] * (c["count"] - 1) + vector) / c["count"]
                norm = np.linalg.norm(updated)
                c["centroid"] = updated / norm if norm > 0 else updated

    def get_cluster(self, cluster_id: str) -> Optional[Dict[str, Any]]:
        return self.clusters.get(cluster_id)

    def get_cluster_stats(self) -> Dict[str, Any]:
        return {
            "total_clusters": len(self.clusters),
            "total_clustered_complaints": sum(c["count"] for c in self.clusters.values())
        }
