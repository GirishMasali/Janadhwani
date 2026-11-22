"""
JANADHWANI Machine Learning Inference Interface
Provides the runtime interface for Department, Category, and Urgency prediction.
Models are loaded once at application startup.
"""

import json
import os
import re
from typing import Dict, List, Optional
import joblib

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
MODELS_DIR = os.path.join(BASE_DIR, "ml", "models")
METADATA_PATH = os.path.join(MODELS_DIR, "metadata.json")

# Rule-based critical urgency indicators (Life/Health/Safety hazards)
CRITICAL_SAFETY_KEYWORDS = [
    (re.compile(r"ಬೆಂಕಿ|ಕಿಡಿ|ಸ್ಪಾರ್ಕ್|ಸ್ಫೋಟ"), "Imminent fire or electrical explosion hazard"),
    (re.compile(r"ವೈರ್ ತೂಗಾಡುತ್ತಿದೆ|ಲೈವ್ ವೈರ್|ಕರೆಂಟ್ ಶಾಕ್|ವೈರ್ ತುಂಡಾಗಿದೆ|ತಂತಿ ತುಂಡಾಗಿ|ತಂತಿ ಬಿದ್ದು|ಶಾಕ್|ವಿದ್ಯುತ್ ಆಘಾತ|ಜೀವಕ್ಕೆ ಅಪಾಯ"), "Hanging live high-voltage electrical cable or shock hazard"),
    (re.compile(r"ಕಲುಷಿತ ನೀರು|ವಾಂತಿ|ಭೇದಿ|ಆಸ್ಪತ್ರೆಗೆ ದಾಖಲು|ಸಾಂಕ್ರಾಮಿಕ"), "Severe public health epidemic / contaminated water outbreak"),
    (re.compile(r"ಮಲಮೂತ್ರ|ಚರಂಡಿ ನೀರು ಉಕ್ಕಿ|ಮ್ಯಾನ್‌ಹೋಲ್ ಮುಚ್ಚಳ ಒಡೆದು"), "Hazardous raw sewage overflow in public pedestrian area"),
    (re.compile(r"ಆಂಬುಲೆನ್ಸ್|ಸಂಚಾರ ಸಂಪೂರ್ಣ ಬಂದ್|ಮರ ಬಿದ್ದು"), "Complete obstruction of arterial emergency vehicle thoroughfare"),
    (re.compile(r"ಕುಸಿಯುವ ಹಂತ|ರಸ್ತೆ ಕುಸಿದು|ಮಕ್ಕಳಿಗೆ ಜೀವಭಯ"), "Imminent structural collapse hazard near school or public space")
]

HIGH_URGENCY_KEYWORDS = [
    (re.compile(r"ಕುಡಿಯುವ ನೀರಿಲ್ಲ|ನೀರು ಸರಬರಾಜು ಇಲ್ಲ|ನೀರು ನಿಂತುಹೋಗಿದೆ"), "Total cessation of essential drinking water supply"),
    (re.compile(r"ಕಸದ ರಾಶಿ|ದುರ್ನಾತ|ಗಬ್ಬು ನಾರುತ್ತಿದೆ"), "Major toxic waste accumulation causing disease risk"),
    (re.compile(r"ಆಳವಾದ ಗುಂಡಿ|ದೊಡ್ಡ ಹೊಂಡ|ಅಪಘಾತ"), "Deep road pothole causing vehicular and pedestrian injury risk"),
    (re.compile(r"ಕತ್ತಲೆಯಲ್ಲಿ ಮುಳುಗಿದ್ದು|ಕಳ್ಳತನದ ಭಯ|ಮಹಿಳೆಯರಿಗೆ"), "Prolonged multi-street blackout compromising citizen safety")
]


class KannadaGrievanceClassifier:
    """Production inference engine for Kannada civic grievance triage."""

    def __init__(self, models_dir: str = MODELS_DIR):
        self.models_dir = models_dir
        self.dept_model = None
        self.cat_model = None
        self.urg_model = None
        self.metadata = {}
        self.loaded = False
        self.load_models()

    def load_models(self) -> bool:
        """Loads models and metadata once into memory."""
        try:
            dept_path = os.path.join(self.models_dir, "department_model.joblib")
            cat_path = os.path.join(self.models_dir, "category_model.joblib")
            urg_path = os.path.join(self.models_dir, "urgency_model.joblib")

            if os.path.exists(dept_path) and os.path.exists(cat_path) and os.path.exists(urg_path):
                self.dept_model = joblib.load(dept_path)
                self.cat_model = joblib.load(cat_path)
                self.urg_model = joblib.load(urg_path)

                if os.path.exists(METADATA_PATH):
                    with open(METADATA_PATH, "r", encoding="utf-8") as f:
                        self.metadata = json.load(f)

                self.loaded = True
                return True
            else:
                self.loaded = False
                return False
        except Exception as e:
            self.loaded = False
            return False

    def predict_department(self, text: str) -> dict:
        """Predicts civic department (7 classes) from Kannada text."""
        if not self.loaded or not self.dept_model:
            return {
                "prediction_type": "department",
                "predicted_class": "other",
                "confidence": 0.0,
                "model_name": "fallback",
                "model_version": "v0.0",
                "is_fallback": True
            }

        probs = self.dept_model.predict_proba([text])[0]
        classes = self.dept_model.classes_
        top_idx = int(probs.argmax())
        return {
            "prediction_type": "department",
            "predicted_class": str(classes[top_idx]),
            "confidence": round(float(probs[top_idx]), 4),
            "model_name": "tfidf_svm_calibrated",
            "model_version": self.metadata.get("model_version", "v1.0.0"),
            "is_fallback": False
        }

    def predict_category(self, text: str, department_hint: Optional[str] = None) -> dict:
        """Predicts specific civic category (24 classes) from Kannada text."""
        if not self.loaded or not self.cat_model:
            return {
                "prediction_type": "category",
                "predicted_class": "general_complaint",
                "confidence": 0.0,
                "model_name": "fallback",
                "model_version": "v0.0",
                "is_fallback": True
            }

        probs = self.cat_model.predict_proba([text])[0]
        classes = self.cat_model.classes_
        top_idx = int(probs.argmax())

        return {
            "prediction_type": "category",
            "predicted_class": str(classes[top_idx]),
            "confidence": round(float(probs[top_idx]), 4),
            "model_name": "tfidf_svm_calibrated",
            "model_version": self.metadata.get("model_version", "v1.0.0"),
            "is_fallback": False
        }

    def evaluate_urgency_rules(self, text: str) -> tuple[Optional[str], Optional[str]]:
        """Evaluates transparent rule-based safety overrides on the complaint text."""
        # Check critical overrides first
        for pattern, reason in CRITICAL_SAFETY_KEYWORDS:
            if pattern.search(text):
                return "critical", reason

        # Check high overrides
        for pattern, reason in HIGH_URGENCY_KEYWORDS:
            if pattern.search(text):
                return "high", reason

        return None, None

    def predict_urgency(self, text: str) -> dict:
        """Hybrid Urgency prediction: Evaluates statistical ML probabilities and applies

        transparent rule-based safety fallback overrides where hazards are identified.
        """
        # 1. Rule-based safety check
        rule_tier, rule_reason = self.evaluate_urgency_rules(text)

        # 2. ML model prediction
        ml_tier = "medium"
        ml_confidence = 0.5
        if self.loaded and self.urg_model:
            probs = self.urg_model.predict_proba([text])[0]
            classes = self.urg_model.classes_
            top_idx = int(probs.argmax())
            ml_tier = str(classes[top_idx])
            ml_confidence = round(float(probs[top_idx]), 4)

        # 3. Decision Logic: Safety override takes precedence if critical or more severe than ML
        urgency_rank = {"low": 1, "medium": 2, "high": 3, "critical": 4}
        rule_rank = urgency_rank.get(rule_tier, 0)
        ml_rank = urgency_rank.get(ml_tier, 0)
        
        # Critical safety overrides always apply; high overrides apply if ML ranked lower
        if rule_tier and (rule_tier == "critical" or rule_rank > ml_rank):
            return {
                "prediction_type": "urgency",
                "predicted_class": rule_tier,
                "confidence": 1.0,
                "model_name": "hybrid_ml_rule_engine",
                "model_version": self.metadata.get("model_version", "v1.0.0"),
                "is_fallback": False,
                "is_rule_override": True,
                "override_reason": rule_reason,
                "ml_baseline_prediction": ml_tier
            }

        return {
            "prediction_type": "urgency",
            "predicted_class": ml_tier,
            "confidence": ml_confidence,
            "model_name": "tfidf_svm_calibrated",
            "model_version": self.metadata.get("model_version", "v1.0.0"),
            "is_fallback": not self.loaded,
            "is_rule_override": False,
            "override_reason": None
        }

    def predict_all(self, text: str) -> dict:
        """Executes full multi-task inference pipeline."""
        dept = self.predict_department(text)
        cat = self.predict_category(text, department_hint=dept["predicted_class"])
        urg = self.predict_urgency(text)
        return {
            "department": dept,
            "category": cat,
            "urgency": urg
        }


# Global inference instance
grievance_classifier = KannadaGrievanceClassifier()
