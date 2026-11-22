"""
JANADHWANI Bilingual Summarization Service
Coordinates Kannada extractive TextRank summarization and English structured brief synthesis.
"""

from typing import Optional
from backend.app.schemas.complaint import ComplaintSummaryStub
from backend.app.nlp.summarization.kannada_extractive import kannada_summarizer
from backend.app.nlp.summarization.english_structured import english_summarizer


class BilingualSummarizationService:
    """Production service generating bilingual summaries for citizen and administrative views."""

    def __init__(self):
        self.kannada_engine = kannada_summarizer
        self.english_engine = english_summarizer

    def summarize(
        self,
        text: str,
        department: Optional[str] = None,
        category: Optional[str] = None,
        ward: Optional[str] = None,
        area: Optional[str] = None,
        urgency: Optional[str] = None
    ) -> ComplaintSummaryStub:
        """Generates extractive Kannada summary and structured English executive summary."""
        # 1. Kannada extractive summary (nullable if short complaint)
        summary_kn = self.kannada_engine.summarize(text)

        # 2. English structured administrative brief (factual, non-hallucinatory)
        summary_en = self.english_engine.summarize(
            text=text,
            department=department,
            category=category,
            ward=ward,
            area=area,
            urgency=urgency
        )

        return ComplaintSummaryStub(
            summary_en=summary_en,
            summary_kn=summary_kn,
            model_name="kannada_textrank_plus_english_structured",
            model_version="v1.0.0"
        )


# Shared singleton instance
summarization_service = BilingualSummarizationService()
