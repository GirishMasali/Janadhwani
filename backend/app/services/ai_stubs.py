"""
Compatibility adapter maintaining backwards compatibility with early-phase imports.
Re-exports the production AIServicePipeline from backend.app.services.ai_pipeline.
"""
from backend.app.services.ai_pipeline import (
    BaseAIComponent,
    IntegratedDepartmentClassifier as BaselineDepartmentClassifier,
    IntegratedCategoryClassifier as BaselineCategoryClassifier,
    IntegratedUrgencyPredictor as BaselineUrgencyPredictor,
    IntegratedDuplicateDetector as SemanticDuplicateDetector,
    IntegratedBilingualSummarizer as BilingualSummarizer,
    AIServicePipeline,
    ai_pipeline,
)

__all__ = [
    "BaseAIComponent",
    "BaselineDepartmentClassifier",
    "BaselineCategoryClassifier",
    "BaselineUrgencyPredictor",
    "SemanticDuplicateDetector",
    "BilingualSummarizer",
    "AIServicePipeline",
    "ai_pipeline",
]
