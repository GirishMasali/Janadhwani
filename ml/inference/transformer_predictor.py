"""
JANADHWANI Advanced ML Inference Engine
Supports IndicBERT / Multilingual Transformer inference for Kannada civic grievances.
Features automatic, zero-crash fallback to Phase 6 Baseline (TF-IDF + Calibrated LinearSVC)
when transformer weights are unavailable or in CPU-constrained environments.
"""

import os
import time
from typing import Dict, Any, Optional
from ml.inference.predictor import KannadaGrievanceClassifier, grievance_classifier

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
INDICBERT_DIR = os.path.join(BASE_DIR, "ml", "models", "indicbert")


class AdvancedKannadaGrievanceClassifier:
    """Advanced Transformer-based classifier with seamless Phase 6 baseline fallback."""

    def __init__(self, model_dir: str = INDICBERT_DIR):
        self.model_dir = model_dir
        self.fallback_classifier = grievance_classifier
        self.transformer_loaded = False
        self.transformer_models = {}
        self.tokenizers = {}
        self.device = None
        self._try_load_transformer()

    def _try_load_transformer(self) -> bool:
        """Attempts to load fine-tuned transformer weights if present in model_dir."""
        try:
            import torch
            from transformers import AutoTokenizer, AutoModelForSequenceClassification

            self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

            for task in ["department", "category", "urgency"]:
                task_path = os.path.join(self.model_dir, f"{task}_model")
                if os.path.exists(task_path) and os.path.exists(os.path.join(task_path, "config.json")):
                    tok = AutoTokenizer.from_pretrained(task_path)
                    mod = AutoModelForSequenceClassification.from_pretrained(task_path).to(self.device)
                    mod.eval()
                    self.tokenizers[task] = tok
                    self.transformer_models[task] = mod

            if len(self.transformer_models) > 0:
                self.transformer_loaded = True
                return True
        except Exception:
            self.transformer_loaded = False
        return False

    def predict_department(self, text: str) -> Dict[str, Any]:
        """Predicts department with IndicBERT if available, otherwise baseline fallback."""
        start_time = time.perf_counter()

        if self.transformer_loaded and "department" in self.transformer_models:
            try:
                import torch
                tok = self.tokenizers["department"]
                mod = self.transformer_models["department"]
                inputs = tok(text, padding=True, truncation=True, max_length=128, return_tensors="pt").to(self.device)
                with torch.no_grad():
                    logits = mod(**inputs).logits
                    probs = torch.softmax(logits, dim=-1).squeeze(0)
                    top_idx = int(torch.argmax(probs).item())
                    predicted_class = mod.config.id2label.get(top_idx, str(top_idx))
                    confidence = round(float(probs[top_idx].item()), 4)

                elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
                return {
                    "prediction_type": "department",
                    "predicted_class": predicted_class,
                    "confidence": confidence,
                    "model_name": "ai4bharat/indic-bert-finetuned",
                    "model_type": "transformer",
                    "is_fallback": False,
                    "inference_time_ms": elapsed_ms
                }
            except Exception:
                pass

        # Fallback to Phase 6 Calibrated LinearSVC
        res = self.fallback_classifier.predict_department(text)
        elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
        return {
            "prediction_type": "department",
            "predicted_class": res["predicted_class"],
            "confidence": res["confidence"],
            "model_name": res["model_name"],
            "model_type": "baseline_fallback",
            "is_fallback": True,
            "fallback_reason": "IndicBERT weights not present; serving Calibrated LinearSVC baseline.",
            "inference_time_ms": elapsed_ms
        }

    def predict_category(self, text: str, department_hint: Optional[str] = None) -> Dict[str, Any]:
        """Predicts category with IndicBERT if available, otherwise baseline fallback."""
        start_time = time.perf_counter()

        if self.transformer_loaded and "category" in self.transformer_models:
            try:
                import torch
                tok = self.tokenizers["category"]
                mod = self.transformer_models["category"]
                inputs = tok(text, padding=True, truncation=True, max_length=128, return_tensors="pt").to(self.device)
                with torch.no_grad():
                    logits = mod(**inputs).logits
                    probs = torch.softmax(logits, dim=-1).squeeze(0)
                    top_idx = int(torch.argmax(probs).item())
                    predicted_class = mod.config.id2label.get(top_idx, str(top_idx))
                    confidence = round(float(probs[top_idx].item()), 4)

                elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
                return {
                    "prediction_type": "category",
                    "predicted_class": predicted_class,
                    "confidence": confidence,
                    "model_name": "ai4bharat/indic-bert-finetuned",
                    "model_type": "transformer",
                    "is_fallback": False,
                    "inference_time_ms": elapsed_ms
                }
            except Exception:
                pass

        res = self.fallback_classifier.predict_category(text, department_hint=department_hint)
        elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
        return {
            "prediction_type": "category",
            "predicted_class": res["predicted_class"],
            "confidence": res["confidence"],
            "model_name": res["model_name"],
            "model_type": "baseline_fallback",
            "is_fallback": True,
            "fallback_reason": "IndicBERT weights not present; serving Calibrated LinearSVC baseline.",
            "inference_time_ms": elapsed_ms
        }

    def predict_urgency(self, text: str) -> Dict[str, Any]:
        """Predicts urgency prioritizing transparent safety rules, then IndicBERT / baseline ML."""
        start_time = time.perf_counter()

        # Rule-based safety overrides apply universally regardless of model architecture
        rule_tier, rule_reason = self.fallback_classifier.evaluate_urgency_rules(text)
        if rule_tier and rule_tier == "critical":
            elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
            return {
                "prediction_type": "urgency",
                "predicted_class": "critical",
                "confidence": 1.0,
                "model_name": "hybrid_safety_rule_override",
                "model_type": "rule_override",
                "is_fallback": False,
                "is_rule_override": True,
                "override_reason": rule_reason,
                "inference_time_ms": elapsed_ms
            }

        if self.transformer_loaded and "urgency" in self.transformer_models:
            try:
                import torch
                tok = self.tokenizers["urgency"]
                mod = self.transformer_models["urgency"]
                inputs = tok(text, padding=True, truncation=True, max_length=128, return_tensors="pt").to(self.device)
                with torch.no_grad():
                    logits = mod(**inputs).logits
                    probs = torch.softmax(logits, dim=-1).squeeze(0)
                    top_idx = int(torch.argmax(probs).item())
                    predicted_class = mod.config.id2label.get(top_idx, str(top_idx))
                    confidence = round(float(probs[top_idx].item()), 4)

                elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
                return {
                    "prediction_type": "urgency",
                    "predicted_class": predicted_class,
                    "confidence": confidence,
                    "model_name": "ai4bharat/indic-bert-finetuned",
                    "model_type": "transformer",
                    "is_fallback": False,
                    "inference_time_ms": elapsed_ms
                }
            except Exception:
                pass

        res = self.fallback_classifier.predict_urgency(text)
        elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
        return {
            "prediction_type": "urgency",
            "predicted_class": res["predicted_class"],
            "confidence": res["confidence"],
            "model_name": res["model_name"],
            "model_type": "baseline_fallback",
            "is_fallback": True,
            "is_rule_override": res.get("is_rule_override", False),
            "override_reason": res.get("override_reason"),
            "inference_time_ms": elapsed_ms
        }

    def predict_all(self, text: str) -> Dict[str, Any]:
        """Runs full multi-task advanced inference."""
        dept = self.predict_department(text)
        cat = self.predict_category(text, department_hint=dept["predicted_class"])
        urg = self.predict_urgency(text)
        return {
            "department": dept,
            "category": cat,
            "urgency": urg
        }


# Singleton instance
advanced_classifier = AdvancedKannadaGrievanceClassifier()
