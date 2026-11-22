from typing import List, Optional
from backend.app.schemas.complaint import (
    ComplaintAnalysisResponse,
    ComplaintSummaryStub,
    DuplicateInfoStub,
    PredictionStub,
)
from ml.inference.predictor import grievance_classifier


class BaseAIComponent:
    """Base interface for all AI/ML pipeline steps."""
    def is_ready(self) -> bool:
        return False


class BaselineDepartmentClassifier(BaseAIComponent):
    """TF-IDF + Calibrated LinearSVC Kannada Department Classifier."""
    def is_ready(self) -> bool:
        return grievance_classifier.loaded

    def predict(self, text: str) -> PredictionStub:
        res = grievance_classifier.predict_department(text)
        return PredictionStub(
            prediction_type="department",
            predicted_class=res["predicted_class"],
            confidence=res["confidence"],
            model_name=res["model_name"],
            model_version=res["model_version"]
        )


class BaselineCategoryClassifier(BaseAIComponent):
    """TF-IDF + Calibrated LinearSVC Kannada Category Classifier."""
    def is_ready(self) -> bool:
        return grievance_classifier.loaded

    def predict(self, text: str, department_hint: Optional[str] = None) -> PredictionStub:
        res = grievance_classifier.predict_category(text, department_hint=department_hint)
        return PredictionStub(
            prediction_type="category",
            predicted_class=res["predicted_class"],
            confidence=res["confidence"],
            model_name=res["model_name"],
            model_version=res["model_version"]
        )


class BaselineUrgencyPredictor(BaseAIComponent):
    """Hybrid ML + Rule-based Kannada Urgency Classifier."""
    def is_ready(self) -> bool:
        return grievance_classifier.loaded

    def predict(self, text: str) -> PredictionStub:
        res = grievance_classifier.predict_urgency(text)
        return PredictionStub(
            prediction_type="urgency",
            predicted_class=res["predicted_class"],
            confidence=res["confidence"],
            model_name=res["model_name"],
            model_version=res["model_version"]
        )


from backend.app.nlp.duplicate_detection.service import duplicate_service


class SemanticDuplicateDetector(BaseAIComponent):
    """Semantic Duplicate Detector using Multilingual Sentence Transformers + Location Proximity."""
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


from backend.app.nlp.summarization.service import summarization_service


class BilingualSummarizer(BaseAIComponent):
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
    """Singleton container managing all AI pipeline components loaded once at startup."""
    def __init__(self):
        self.department_classifier = BaselineDepartmentClassifier()
        self.category_classifier = BaselineCategoryClassifier()
        self.urgency_predictor = BaselineUrgencyPredictor()
        self.duplicate_detector = SemanticDuplicateDetector()
        self.summarizer = BilingualSummarizer()
        self.loaded = False

    def load_models(self):
        """Loads models once at application startup. Avoids per-request reloads."""
        loaded = grievance_classifier.load_models()
        self.loaded = loaded
        return loaded

    def analyze_complaint(self, complaint_id: str, text: str, status: str = "submitted") -> ComplaintAnalysisResponse:
        """Executes the AI intelligence pipeline on a complaint."""
        dept = self.department_classifier.predict(text)
        cat = self.category_classifier.predict(text, dept.predicted_class)
        urg = self.urgency_predictor.predict(text)
        dup = self.duplicate_detector.find_duplicates(complaint_id, text, department=dept.predicted_class)
        summ = self.summarizer.summarize(text, dept.predicted_class, cat.predicted_class, urgency=urg.predicted_class)

        return ComplaintAnalysisResponse(
            complaint_id=complaint_id,
            status=status,
            department=dept,
            category=cat,
            urgency=urg,
            duplicate=dup,
            summary=summ,
            note="All AI components active: Baseline ML (Department, Category, Urgency), Semantic Duplicate Detection, and Bilingual Summarization."
        )


# Global singleton instance loaded once
ai_pipeline = AIServicePipeline()
