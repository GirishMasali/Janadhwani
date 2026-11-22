import pytest
from ml.inference.transformer_predictor import AdvancedKannadaGrievanceClassifier, advanced_classifier


def test_advanced_classifier_initialization_and_fallback_ready():
    """Verify that AdvancedKannadaGrievanceClassifier initializes cleanly and has active fallback."""
    classifier = AdvancedKannadaGrievanceClassifier()
    assert classifier.fallback_classifier is not None
    assert classifier.fallback_classifier.loaded is True


def test_advanced_department_prediction_with_fallback():
    """Verify department prediction on Kannada grievances with transparent fallback telemetry."""
    text = "ಕುಡಿಯುವ ನೀರಿನ ಪೈಪ್ ಒಡೆದು ರಸ್ತೆಯಲ್ಲಿ ನೀರು ಹರಿಯುತ್ತಿದೆ."
    res = advanced_classifier.predict_department(text)

    assert res["prediction_type"] == "department"
    assert res["predicted_class"] == "water_supply"
    assert 0.0 <= res["confidence"] <= 1.0
    assert res["confidence"] > 0.4
    assert res["model_type"] in ["transformer", "baseline_fallback"]
    assert "inference_time_ms" in res
    assert res["inference_time_ms"] > 0.0


def test_advanced_category_prediction_with_fallback():
    """Verify category prediction matches fine-grained civic issues."""
    text = "ರಸ್ತೆಯಲ್ಲಿ ದೊಡ್ಡ ಗುಂಡಿಗಳು ಬಿದ್ದಿದ್ದು ವಾಹನ ಸಂಚಾರ ಅಸಾಧ್ಯವಾಗಿದೆ."
    res = advanced_classifier.predict_category(text, department_hint="roads")

    assert res["prediction_type"] == "category"
    assert res["predicted_class"] == "pothole"
    assert res["confidence"] > 0.3
    assert res["model_type"] in ["transformer", "baseline_fallback"]


def test_advanced_urgency_prediction_prioritizes_safety_rules():
    """Verify that life-safety rules take precedence in advanced classifier as well."""
    # Critical electrical explosion / fire
    hazard_text = "ಟ್ರಾನ್ಸ್‌ಫಾರ್ಮರ್‌ನಲ್ಲಿ ಬೆಂಕಿ ಕಾಣಿಸಿಕೊಂಡಿದ್ದು ಕಿಡಿಗಳು ಬರುತ್ತಿವೆ, ಜೀವಕ್ಕೆ ಅಪಾಯವಿದೆ!"
    hazard_res = advanced_classifier.predict_urgency(hazard_text)

    assert hazard_res["prediction_type"] == "urgency"
    assert hazard_res["predicted_class"] == "critical"
    assert hazard_res["confidence"] == 1.0
    assert hazard_res["is_rule_override"] is True

    # Routine non-hazardous issue
    routine_text = "ಬೀದಿ ದೀಪಗಳು ಸರಿಯಾಗಿ ಬೆಳಗುತ್ತಿಲ್ಲ."
    routine_res = advanced_classifier.predict_urgency(routine_text)
    assert routine_res["predicted_class"] in ["low", "medium", "high"]
    assert 0.0 <= routine_res["confidence"] <= 1.0


def test_advanced_predict_all_multitask_pipeline():
    """Verify multi-task execution produces department, category, and urgency predictions."""
    sample_text = "ಬೆಸ್ಕಾಂ ವ್ಯಾಪ್ತಿಯಲ್ಲಿ ನಿರಂತರ ವಿದ್ಯುತ್ ಕಡಿತವಾಗಿದ್ದು ಕರೆಂಟ್ ಇಲ್ಲ."
    results = advanced_classifier.predict_all(sample_text)

    assert "department" in results
    assert "category" in results
    assert "urgency" in results

    assert results["department"]["predicted_class"] == "electricity"
    assert results["department"]["confidence"] > 0.5
    assert results["category"]["confidence"] > 0.0
    assert results["urgency"]["predicted_class"] in ["low", "medium", "high", "critical"]
