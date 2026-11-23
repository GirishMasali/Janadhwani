"""
JANADHWANI End-to-End AI Intelligence Pipeline Orchestrator.

Integrates:
- Phase 4: Kannada text cleaning & Unicode NFC normalization
- Phase 6/7: Multi-task grievance triage (Department, Category, Urgency) via SVM or IndicBERT
- Phase 8: Semantic duplicate detection & clustering via multilingual embeddings
- Phase 9: Bilingual summarization (Extractive Kannada TextRank + Structured English Brief)
- Phase 13: Geospatial entity extraction & ward distress scoring
- Phase 14: Direct Kannada Speech-to-Text integration
"""
import time
from typing import Dict, Any, Optional, List
from pydantic import BaseModel

from backend.app.core.config import settings
from backend.app.schemas.complaint import (
    ComplaintAnalysisResponse,
    ComplaintSummaryStub,
    DuplicateInfoStub,
    PredictionStub,
)
from backend.app.nlp.preprocessing import kannada_pipeline
from backend.app.nlp.duplicate_detection.service import duplicate_service
from backend.app.nlp.summarization.service import summarization_service
from ml.inference.predictor import grievance_classifier
from ml.inference.transformer_predictor import advanced_classifier


class BaseAIComponent:
    """Base interface for all AI/ML pipeline steps."""
    def is_ready(self) -> bool:
        return False


class IntegratedDepartmentClassifier(BaseAIComponent):
    """Department classifier supporting SVM and IndicBERT backends."""
    def __init__(self, backend: str = "svm"):
        self.backend = backend

    def is_ready(self) -> bool:
        if self.backend in ["indicbert", "transformer"]:
            return advanced_classifier.is_ready()
        return grievance_classifier.loaded

    def predict(self, text: str) -> PredictionStub:
        if self.backend in ["indicbert", "transformer"]:
            res = advanced_classifier.predict_department(text)
        else:
            res = grievance_classifier.predict_department(text)

        return PredictionStub(
            prediction_type="department",
            predicted_class=res["predicted_class"],
            confidence=res["confidence"],
            model_name=res["model_name"],
            model_version=res.get("model_version", "v1.0")
        )


class IntegratedCategoryClassifier(BaseAIComponent):
    """Category classifier with department context conditioning."""
    def __init__(self, backend: str = "svm"):
        self.backend = backend

    def is_ready(self) -> bool:
        if self.backend in ["indicbert", "transformer"]:
            return advanced_classifier.is_ready()
        return grievance_classifier.loaded

    def predict(self, text: str, department_hint: Optional[str] = None) -> PredictionStub:
        if self.backend in ["indicbert", "transformer"]:
            res = advanced_classifier.predict_category(text, department_hint=department_hint)
        else:
            res = grievance_classifier.predict_category(text, department_hint=department_hint)

        return PredictionStub(
            prediction_type="category",
            predicted_class=res["predicted_class"],
            confidence=res["confidence"],
            model_name=res["model_name"],
            model_version=res.get("model_version", "v1.0")
        )


class IntegratedUrgencyPredictor(BaseAIComponent):
    """Urgency classifier combining ML predictions and safety rule overrides."""
    def __init__(self, backend: str = "svm"):
        self.backend = backend

    def is_ready(self) -> bool:
        if self.backend in ["indicbert", "transformer"]:
            return advanced_classifier.is_ready()
        return grievance_classifier.loaded

    def predict(self, text: str) -> PredictionStub:
        if self.backend in ["indicbert", "transformer"]:
            res = advanced_classifier.predict_urgency(text)
        else:
            res = grievance_classifier.predict_urgency(text)

        return PredictionStub(
            prediction_type="urgency",
            predicted_class=res["predicted_class"],
            confidence=res["confidence"],
            model_name=res["model_name"],
            model_version=res.get("model_version", "v1.0")
        )


class IntegratedDuplicateDetector(BaseAIComponent):
    """Semantic Duplicate Detector using Multilingual Sentence Transformers + Proximity."""
    def is_ready(self) -> bool:
        return True

    def find_duplicates(
        self,
        complaint_id: str,
        text: str,
        department: Optional[str] = None,
        ward: Optional[str] = None,
        area: Optional[str] = None
    ) -> DuplicateInfoStub:
        return duplicate_service.find_duplicates(
            complaint_text=text,
            complaint_id=complaint_id,
            department=department,
            ward=ward,
            area=area
        )


class IntegratedBilingualSummarizer(BaseAIComponent):
    """Bilingual Summarizer combining Kannada TextRank and English structured briefs."""
    def is_ready(self) -> bool:
        return True

    def summarize(
        self,
        text: str,
        department: Optional[str] = None,
        category: Optional[str] = None,
        ward: Optional[str] = None,
        area: Optional[str] = None,
        urgency: Optional[str] = None
    ) -> ComplaintSummaryStub:
        return summarization_service.summarize(
            text=text,
            department=department,
            category=category,
            ward=ward,
            area=area,
            urgency=urgency
        )


class AIServicePipeline:
    """Production Singleton Container coordinating all AI pipeline stages."""

    def __init__(self, backend: Optional[str] = None):
        self.backend = backend or settings.MODEL_BACKEND
        self.department_classifier = IntegratedDepartmentClassifier(self.backend)
        self.category_classifier = IntegratedCategoryClassifier(self.backend)
        self.urgency_predictor = IntegratedUrgencyPredictor(self.backend)
        self.duplicate_detector = IntegratedDuplicateDetector()
        self.summarizer = IntegratedBilingualSummarizer()
        self.loaded = False

    def load_models(self) -> bool:
        """Loads models once at application startup. Avoids per-request reloads."""
        loaded_baseline = grievance_classifier.load_models()
        self.loaded = loaded_baseline
        return loaded_baseline

    def analyze_complaint(
        self,
        complaint_id: str,
        text: str,
        status: str = "submitted",
        ward: Optional[str] = None,
        area: Optional[str] = None,
    ) -> ComplaintAnalysisResponse:
        """
        Executes end-to-end multi-task AI analysis on a citizen grievance text.
        Directly executes Kannada NLP models without translation.
        """
        start_time = time.perf_counter()

        # Step 1: Normalize & clean text
        cleaned_text = kannada_pipeline.storage_clean(text)

        # Step 2: Department classification
        dept = self.department_classifier.predict(cleaned_text)

        # Step 3: Category classification with department conditioning
        cat = self.category_classifier.predict(cleaned_text, dept.predicted_class)

        # Step 4: Urgency prediction with safety rule overrides
        urg = self.urgency_predictor.predict(cleaned_text)

        # Step 5: Duplicate detection & cluster assignment
        dup = self.duplicate_detector.find_duplicates(
            complaint_id=complaint_id,
            text=cleaned_text,
            department=dept.predicted_class,
            ward=ward,
            area=area
        )

        # Step 6: Bilingual summarization (KN TextRank + EN Structured)
        summ = self.summarizer.summarize(
            text=text,
            department=dept.predicted_class,
            category=cat.predicted_class,
            ward=ward,
            area=area,
            urgency=urg.predicted_class
        )

        elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)

        return ComplaintAnalysisResponse(
            complaint_id=complaint_id,
            status=status,
            department=dept,
            category=cat,
            urgency=urg,
            duplicate=dup,
            summary=summ,
            note=(
                f"All AI components active in Phase 15 End-to-End Pipeline: "
                f"Model={dept.model_name}, Backend={self.backend}, Latency={elapsed_ms}ms."
            )
        )


# Global singleton instance
ai_pipeline = AIServicePipeline()
