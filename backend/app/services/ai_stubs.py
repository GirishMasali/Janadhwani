from typing import List, Optional
from backend.app.schemas.complaint import (
    ComplaintAnalysisResponse,
    ComplaintSummaryStub,
    DuplicateInfoStub,
    PredictionStub,
)


class BaseAIComponent:
    """Base interface for all AI/ML pipeline steps."""
    def is_ready(self) -> bool:
        return False


class DepartmentClassifierStub(BaseAIComponent):
    """Stub for Kannada Department Classifier (Replaced in Phase 6/7)."""
    def predict(self, text: str) -> PredictionStub:
        return PredictionStub(
            prediction_type="department",
            predicted_class="Not implemented yet.",
            confidence=0.0,
            model_name="stub",
            model_version="v0.0"
        )


class CategoryClassifierStub(BaseAIComponent):
    """Stub for Kannada Category Classifier (Replaced in Phase 6/7)."""
    def predict(self, text: str, department_hint: Optional[str] = None) -> PredictionStub:
        return PredictionStub(
            prediction_type="category",
            predicted_class="Not implemented yet.",
            confidence=0.0,
            model_name="stub",
            model_version="v0.0"
        )


class UrgencyPredictorStub(BaseAIComponent):
    """Stub for Urgency Predictor (Replaced in Phase 6/7)."""
    def predict(self, text: str) -> PredictionStub:
        return PredictionStub(
            prediction_type="urgency",
            predicted_class="Not implemented yet.",
            confidence=0.0,
            model_name="stub",
            model_version="v0.0"
        )


class DuplicateDetectorStub(BaseAIComponent):
    """Stub for Semantic Duplicate Detector (Replaced in Phase 8)."""
    def find_duplicates(self, complaint_id: str, text: str) -> DuplicateInfoStub:
        return DuplicateInfoStub(
            is_duplicate=False,
            duplicate_status="Not implemented yet.",
            confidence_score=0.0,
            similar_complaint_ids=[],
            cluster_id=None
        )


class SummarizerStub(BaseAIComponent):
    """Stub for Bilingual Extractive Summarizer (Replaced in Phase 9)."""
    def summarize(self, text: str, department: Optional[str] = None, category: Optional[str] = None) -> ComplaintSummaryStub:
        return ComplaintSummaryStub(
            summary_en="Not implemented yet.",
            summary_kn="Not implemented yet.",
            model_name="stub",
            model_version="v0.0"
        )


class AIServicePipeline:
    """Singleton container managing all AI pipeline components loaded once at startup."""
    def __init__(self):
        self.department_classifier = DepartmentClassifierStub()
        self.category_classifier = CategoryClassifierStub()
        self.urgency_predictor = UrgencyPredictorStub()
        self.duplicate_detector = DuplicateDetectorStub()
        self.summarizer = SummarizerStub()
        self.loaded = False

    def load_models(self):
        """Loads models once at application startup. Avoids per-request reloads."""
        # In Phase 3, initialize stubs
        self.loaded = True

    def analyze_complaint(self, complaint_id: str, text: str, status: str = "submitted") -> ComplaintAnalysisResponse:
        """Executes the AI intelligence pipeline on a complaint."""
        dept = self.department_classifier.predict(text)
        cat = self.category_classifier.predict(text, dept.predicted_class)
        urg = self.urgency_predictor.predict(text)
        dup = self.duplicate_detector.find_duplicates(complaint_id, text)
        summ = self.summarizer.summarize(text, dept.predicted_class, cat.predicted_class)

        return ComplaintAnalysisResponse(
            complaint_id=complaint_id,
            status=status,
            department=dept,
            category=cat,
            urgency=urg,
            duplicate=dup,
            summary=summ,
            note="AI components currently in Phase 3 stub mode."
        )


# Global singleton instance loaded once
ai_pipeline = AIServicePipeline()
