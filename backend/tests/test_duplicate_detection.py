import pytest
import numpy as np
from backend.app.nlp.duplicate_detection.embedder import (
    sentence_embedder,
    KannadaSentenceEmbedder,
    SubwordCharTFIDFEmbedder,
)
from backend.app.nlp.duplicate_detection.matcher import (
    SemanticDuplicateMatcher,
    compute_cosine_similarity,
    compute_location_adjusted_similarity,
)
from backend.app.nlp.duplicate_detection.clustering import IncrementalClusterManager
from backend.app.nlp.duplicate_detection.service import DuplicateDetectionService


def test_embedder_initialization_and_normalized_vector():
    """Verify sentence embedder returns an L2-normalized float32 NumPy vector."""
    text = "ನಮ್ಮ ಬಡಾವಣೆಯಲ್ಲಿ ಕುಡಿಯುವ ನೀರು ಬರುತ್ತಿಲ್ಲ."
    vec = sentence_embedder.embed_text(text)

    assert isinstance(vec, np.ndarray)
    assert vec.dtype == np.float32
    assert len(vec.shape) == 1
    assert vec.shape[0] in [384, 512, 768]  # MiniLM=384, TFIDF fallback=512
    norm = np.linalg.norm(vec)
    assert pytest.approx(norm, 1e-4) == 1.0


def test_subword_char_tfidf_offline_fallback():
    """Verify that SubwordCharTFIDFEmbedder operates reliably offline."""
    fallback = SubwordCharTFIDFEmbedder(max_features=256)
    vec1 = fallback.embed_text("ರಸ್ತೆಯಲ್ಲಿ ದೊಡ್ಡ ಗುಂಡಿಗಳು ಬಿದ್ದಿವೆ.")
    vec2 = fallback.embed_text("ಮೇನ್ ರೋಡ್‌ನಲ್ಲಿ ದೊಡ್ಡ ಪಾಟ್‌ಹೋಲ್ ಬಿದ್ದಿವೆ.")
    vec3 = fallback.embed_text("ವಿದ್ಯುತ್ ಟ್ರಾನ್ಸ್‌ಫಾರ್ಮರ್ ಸುಟ್ಟುಹೋಗಿದೆ.")

    sim_related = compute_cosine_similarity(vec1, vec2)
    sim_unrelated = compute_cosine_similarity(vec1, vec3)

    assert sim_related > sim_unrelated
    assert pytest.approx(np.linalg.norm(vec1), 1e-4) == 1.0


def test_cosine_similarity_direct_kannada_paraphrases():
    """Verify high semantic similarity between authentic Kannada paraphrased complaints."""
    # Paraphrase pair 1: Water supply stoppage
    text1 = "ನಮ್ಮ ಜಯನಗರ 4ನೇ ಬ್ಲಾಕ್‌ನಲ್ಲಿ ಕಳೆದ ಮೂರು ದಿನಗಳಿಂದ ಕುಡಿಯುವ ನೀರು ಬರುತ್ತಿಲ್ಲ."
    text2 = "ಜಯನಗರ ನಾಲ್ಕನೇ ಬ್ಲಾಕ್ ನಿವಾಸಿಗಳಿಗೆ ಮೂರು ದಿನಗಳಿಂದ ಕಾವೇರಿ ನೀರು ಸರಬರಾಜು ಆಗುತ್ತಿಲ್ಲ."
    v1 = sentence_embedder.embed_text(text1)
    v2 = sentence_embedder.embed_text(text2)
    sim = compute_cosine_similarity(v1, v2)

    assert sim > 0.85, f"Expected high paraphrase similarity, got {sim}"


def test_location_and_department_adjusted_similarity():
    """Verify municipal composite similarity rewards same ward and penalizes cross-department mismatches."""
    raw_sim = 0.90

    # Same department, same ward: bonus
    sim_same, adj_same = compute_location_adjusted_similarity(
        raw_sim,
        ward_a="153",
        ward_b="153",
        department_a="water_supply",
        department_b="water_supply",
        category_a="no_supply",
        category_b="no_supply"
    )
    assert sim_same >= 0.95
    assert adj_same["location_match"] is True

    # Differing department: severe penalty
    sim_diff, adj_diff = compute_location_adjusted_similarity(
        raw_sim,
        ward_a="153",
        ward_b="153",
        department_a="water_supply",
        department_b="street_lights",
        category_a="no_supply",
        category_b="light_not_working"
    )
    assert sim_diff < 0.70
    assert adj_diff["department_match"] is False


def test_incremental_cluster_manager_lifecycle():
    """Verify cluster creation, complaint attachment, and centroid updating."""
    cm = IncrementalClusterManager()
    dummy_vec1 = np.array([1.0, 0.0, 0.0], dtype=np.float32)
    dummy_vec2 = np.array([0.8, 0.6, 0.0], dtype=np.float32)

    cluster_id = cm.create_cluster(
        primary_complaint_id="comp-001",
        department="water_supply",
        ward="153",
        centroid_vector=dummy_vec1
    )
    assert cluster_id.startswith("CLUST-water_supply-ward_153-")
    cluster = cm.get_cluster(cluster_id)
    assert cluster["count"] == 1
    assert "comp-001" in cluster["complaint_ids"]

    # Add second complaint
    cm.add_to_cluster(cluster_id, "comp-002", dummy_vec2)
    cluster = cm.get_cluster(cluster_id)
    assert cluster["count"] == 2
    assert "comp-002" in cluster["complaint_ids"]
    assert cluster["centroid"][0] > 0.8


def test_duplicate_service_registration_and_detection_flow():
    """Verify end-to-end duplicate detection service: initial registration -> duplicate match."""
    service = DuplicateDetectionService(threshold=0.82)

    complaint_1 = "ನಮ್ಮ ಬಡಾವಣೆಯ ಬೀದಿ ದೀಪಗಳು ಕಳೆದ ಒಂದು ವಾರದಿಂದ ಬೆಳಗುತ್ತಿಲ್ಲ."
    complaint_2 = "ಬೀದಿ ದೀಪ ಕೆಟ್ಟುಹೋಗಿದ್ದು ರಾತ್ರಿ ವೇಳೆ ಕತ್ತಲು ಆವರಿಸಿದೆ, ಲೈಟ್ ದುರಸ್ತಿ ಮಾಡಿ."
    unrelated = "ಕುಡಿಯುವ ನೀರಿನ ಪೈಪ್ ಒಡೆದು ರಸ್ತೆಯಲ್ಲಿ ನೀರು ಹರಿಯುತ್ತಿದೆ."

    # Register first complaint (unique)
    res1 = service.register_complaint(
        complaint_id="c-street-1",
        complaint_text=complaint_1,
        department="street_lights",
        ward="153",
        area="Jayanagar"
    )
    assert res1.is_duplicate is False
    assert res1.duplicate_status == "Unique complaint."

    # Check duplicate complaint
    res2 = service.find_duplicates(
        complaint_text=complaint_2,
        complaint_id="c-street-2",
        department="street_lights",
        ward="153",
        area="Jayanagar"
    )
    assert res2.is_duplicate is True
    assert res2.duplicate_status == "Duplicate detected."
    assert "c-street-1" in res2.similar_complaint_ids
    assert res2.confidence_score > 0.80
    assert res2.cluster_id is not None

    # Check unrelated complaint
    res3 = service.find_duplicates(
        complaint_text=unrelated,
        complaint_id="c-water-1",
        department="water_supply",
        ward="153",
        area="Jayanagar"
    )
    assert res3.is_duplicate is False
    assert res3.duplicate_status == "Unique complaint."
