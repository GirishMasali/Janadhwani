import pytest
import time
from ml.inference.predictor import KannadaGrievanceClassifier, grievance_classifier
from backend.app.schemas.complaint import PredictionStub


def test_baseline_classifier_model_loading_and_metadata():
    """Verify that KannadaGrievanceClassifier loads all baseline models and metadata successfully."""
    classifier = KannadaGrievanceClassifier()
    loaded = classifier.load_models()
    assert loaded is True
    assert classifier.loaded is True
    assert classifier.metadata is not None
    assert "model_version" in classifier.metadata
    assert "models" in classifier.metadata
    assert "department" in classifier.metadata["models"]
    assert "category" in classifier.metadata["models"]
    assert "urgency" in classifier.metadata["models"]


def test_baseline_department_prediction_on_kannada_grievances():
    """Verify accurate department classification across authentic Kannada grievance complaints."""
    test_cases = [
        ("ಕುಡಿಯುವ ನೀರಿನ ಪೈಪ್ ಒಡೆದು ರಸ್ತೆಯಲ್ಲಿ ನೀರು ಹರಿಯುತ್ತಿದೆ.", "water_supply"),
        ("ಬೆಸ್ಕಾಂ ವ್ಯಾಪ್ತಿಯಲ್ಲಿ ನಿರಂತರ ವಿದ್ಯುತ್ ಕಡಿತವಾಗಿದ್ದು ಕರೆಂಟ್ ಇಲ್ಲ.", "electricity"),
        ("ಮುಖ್ಯ ರಸ್ತೆಯಲ್ಲಿ ಆಳವಾದ ಗುಂಡಿಗಳು ಬಿದ್ದಿದ್ದು ವಾಹನ ಸವಾರರು ಕೆಳಗೆ ಬೀಳುತ್ತಿದ್ದಾರೆ.", "roads"),
        ("ಕಸದ ರಾಶಿ ಬಿದ್ದಿದ್ದು ದುರ್ನಾತ ಬೀರುತ್ತಿದೆ, ಕಸ ಸಂಗ್ರಹಿಸಲು ವಾಹನ ಬರುತ್ತಿಲ್ಲ.", "sanitation"),
        ("ನಮ್ಮ ಬಡಾವಣೆಯ ಬೀದಿ ದೀಪಗಳು ಕೆಟ್ಟುಹೋಗಿದ್ದು ರಾತ್ರಿ ವೇಳೆ ಕತ್ತಲು ಆವರಿಸಿದೆ.", "street_lights"),
        ("ಬಸ್ ನಿಲ್ದಾಣದಲ್ಲಿ ಬಸ್ಸುಗಳು ನಿಲ್ಲುತ್ತಿಲ್ಲ ಮತ್ತು ತೀವ್ರ ವಿಳಂಬವಾಗುತ್ತಿದೆ.", "public_transport"),
    ]

    for text, expected_dept in test_cases:
        res = grievance_classifier.predict_department(text)
        assert res["predicted_class"] == expected_dept, f"Failed on text '{text}': expected {expected_dept}, got {res['predicted_class']}"
        assert 0.0 <= res["confidence"] <= 1.0
        assert res["confidence"] > 0.4, f"Confidence too low for '{text}': {res['confidence']}"
        assert any(term in res["model_name"].lower() for term in ["svm", "linear_svc", "tfidf", "baseline"])


def test_baseline_category_prediction_with_and_without_hint():
    """Verify category classification matches fine-grained civic issues."""
    # Pipeline leakage under water_supply
    leak_res = grievance_classifier.predict_category(
        "ಕುಡಿಯುವ ನೀರಿನ ಪೈಪ್ ಒಡೆದು ರಸ್ತೆಯಲ್ಲಿ ನೀರು ಹರಿಯುತ್ತಿದೆ.",
        department_hint="water_supply"
    )
    assert leak_res["predicted_class"] == "pipeline_leakage"
    assert leak_res["confidence"] > 0.3

    # Potholes under roads
    pothole_res = grievance_classifier.predict_category(
        "ರಸ್ತೆಯಲ್ಲಿ ದೊಡ್ಡ ಗುಂಡಿಗಳು ಬಿದ್ದಿವೆ.",
        department_hint="roads"
    )
    assert pothole_res["predicted_class"] == "pothole"

    # Garbage accumulation under sanitation
    garbage_res = grievance_classifier.predict_category(
        "ಕಸದ ರಾಶಿ ಬಿದ್ದಿದ್ದು ಕಸ ಸಂಗ್ರಹಿಸುತ್ತಿಲ್ಲ.",
        department_hint="sanitation"
    )
    assert garbage_res["predicted_class"] in ["garbage_accumulation", "waste_collection_problem"]


def test_baseline_urgency_prediction_and_critical_rule_overrides():
    """Verify hybrid urgency classification: ML predictions + mandatory life-safety rule overrides."""
    # Normal non-urgent complaint
    routine_text = "ಬೀದಿ ದೀಪ ಕೆಲಸ ಮಾಡುತ್ತಿಲ್ಲ."
    routine_res = grievance_classifier.predict_urgency(routine_text)
    assert routine_res["predicted_class"] in ["low", "medium", "high"]

    # Critical life-threatening safety override: Fire / sparks on transformer
    hazard_text = "ಟ್ರಾನ್ಸ್‌ಫಾರ್ಮರ್‌ನಲ್ಲಿ ಬೆಂಕಿ ಕಾಣಿಸಿಕೊಂಡಿದ್ದು ಕಿಡಿಗಳು ಬರುತ್ತಿವೆ, ಜೀವಕ್ಕೆ ಅಪಾಯವಿದೆ!"
    hazard_res = grievance_classifier.predict_urgency(hazard_text)
    assert hazard_res["predicted_class"] == "critical"
    assert hazard_res["confidence"] == 1.0
    assert hazard_res["is_rule_override"] is True
    assert "rule" in hazard_res["model_name"]

    # Critical life-threatening safety override: Electrocution risk / live wire fallen
    wire_hazard_text = "ವಿದ್ಯುತ್ ತಂತಿ ತುಂಡಾಗಿ ನೀರಿನಲ್ಲಿ ಬಿದ್ದಿದೆ, ಶಾಕ್ ಹೊಡೆಯುವ ಅಪಾಯವಿದೆ!"
    wire_res = grievance_classifier.predict_urgency(wire_hazard_text)
    assert wire_res["predicted_class"] == "critical"
    assert wire_res["confidence"] == 1.0
    assert wire_res["is_rule_override"] is True


def test_baseline_inference_latency_budget():
    """Verify that complete pipeline inference finishes well within real-time latency budget (< 50ms per complaint)."""
    text = "ನಮ್ಮ ಏರಿಯಾದಲ್ಲಿ ರಸ್ತೆ ಹಾಳಾಗಿದ್ದು ನೀರು ನಿಂತಿದೆ."
    start = time.perf_counter()
    for _ in range(20):
        grievance_classifier.predict_all(text)
    duration = time.perf_counter() - start
    avg_latency_ms = (duration / 20) * 1000
    assert avg_latency_ms < 50.0, f"Average inference latency too high: {avg_latency_ms:.2f}ms"


def test_fallback_behavior_on_empty_or_whitespace_input():
    """Verify graceful handling when input is empty or invalid whitespace."""
    dept_res = grievance_classifier.predict_department("   ")
    assert dept_res["predicted_class"] in ["other", "water_supply", "electricity", "roads", "sanitation", "street_lights", "public_transport"]
    assert dept_res["confidence"] >= 0.0

    all_res = grievance_classifier.predict_all("")
    assert "department" in all_res
    assert "category" in all_res
    assert "urgency" in all_res
