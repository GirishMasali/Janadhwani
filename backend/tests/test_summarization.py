import pytest
from backend.app.nlp.summarization.kannada_extractive import kannada_summarizer, KannadaExtractiveSummarizer
from backend.app.nlp.summarization.english_structured import english_summarizer, EnglishStructuredSummarizer
from backend.app.nlp.summarization.service import summarization_service, BilingualSummarizationService


def test_kannada_extractive_short_complaint_handling():
    """Verify that short 1-sentence complaints are not artificially bloated and return None."""
    short_text = "ನಮ್ಮ ರಸ್ತೆಯಲ್ಲಿ ಬೀದಿ ದೀಪಗಳು ಕೆಟ್ಟುಹೋಗಿವೆ."
    summary_kn = kannada_summarizer.summarize(short_text)
    assert summary_kn is None


def test_kannada_extractive_multi_sentence_textrank():
    """Verify that multi-sentence Kannada complaints extract the most informative core sentences."""
    long_complaint = (
        "ನಮ್ಮ ಜಯನಗರ 4ನೇ ಬ್ಲಾಕ್‌ನಲ್ಲಿ ಕಳೆದ ಮೂರು ದಿನಗಳಿಂದ ಕಾವೇರಿ ಕುಡಿಯುವ ನೀರು ಸಂಪೂರ್ಣ ಸ್ಥಗಿತಗೊಂಡಿದೆ. "
        "ಇಲ್ಲಿನ ನಿವಾಸಿಗಳು ಮತ್ತು ವೃದ್ಧರು ಕುಡಿಯುವ ನೀರಿಲ್ಲದೆ ತೀವ್ರ ಸಂಕಷ್ಟ ಅನುಭವಿಸುತ್ತಿದ್ದಾರೆ. "
        "ನಾವು ಜಲಮಂಡಳಿ ಕಚೇರಿಗೆ ಹಲವು ಬಾರಿ ದೂರು ನೀಡಿದ್ದರೂ ಯಾವುದೇ ಪ್ರಯೋಜನವಾಗಿಲ್ಲ. "
        "ದಯವಿಟ್ಟು ತಕ್ಷಣವೇ ನೀರಿನ ಲೈನ್ ಪರಿಶೀಲಿಸಿ ಸರಬರಾಜು ಪುನರಾರಂಭಿಸಬೇಕಾಗಿ ವಿನಂತಿ."
    )
    summary_kn = kannada_summarizer.summarize(long_complaint, target_sentences=2)

    assert summary_kn is not None
    assert isinstance(summary_kn, str)
    # Must retain core issue
    assert "ನೀರು" in summary_kn
    # Must be shorter than original text
    assert len(summary_kn) < len(long_complaint)


def test_english_structured_duration_and_impact_extraction():
    """Verify deterministic extraction of duration and hazard markers from Kannada text."""
    summarizer = EnglishStructuredSummarizer()

    # Duration extraction: numerals and words
    text1 = "ಕಳೆದ ೩ ದಿನಗಳಿಂದ ವಿದ್ಯುತ್ ವ್ಯತ್ಯಯವಾಗಿದೆ."
    dur1 = summarizer.extract_duration(text1)
    assert dur1 == "3 days"

    text2 = "ಒಂದು ವಾರದಿಂದ ಕಸ ಸಂಗ್ರಹಿಸಲು ವಾಹನ ಬಂದಿಲ್ಲ."
    dur2 = summarizer.extract_duration(text2)
    assert dur2 == "1 week"

    # Impact extraction
    hazard_text = "ಟ್ರಾನ್ಸ್‌ಫಾರ್ಮರ್‌ನಲ್ಲಿ ಬೆಂಕಿ ಕಿಡಿಗಳು ಬರುತ್ತಿದ್ದು ಜೀವಕ್ಕೆ ಅಪಾಯವಿದೆ."
    impact = summarizer.extract_impact(hazard_text)
    assert impact == "imminent fire and explosion hazard"


def test_english_structured_summary_composition():
    """Verify clean composition of English administrative executive brief."""
    text = "ಮುಖ್ಯ ರಸ್ತೆಯಲ್ಲಿ ಆಳವಾದ ದೊಡ್ಡ ಗುಂಡಿ ಬಿದ್ದಿದ್ದು ಅಪಘಾತಗಳು ಸಂಭವಿಸುತ್ತಿವೆ, ಕಳೆದ ೨ ದಿನಗಳಿಂದ ವಾಹನ ಸವಾರರು ಬೀಳುತ್ತಿದ್ದಾರೆ."
    summary_en = english_summarizer.summarize(
        text=text,
        department="roads",
        category="pothole",
        ward="153",
        area="Jayanagar",
        urgency="high"
    )

    assert "Roads & Infrastructure" in summary_en
    assert "Deep Road Potholes" in summary_en
    assert "Jayanagar" in summary_en
    assert "Ward 153" in summary_en
    assert "2 days" in summary_en
    assert "accident risk" in summary_en


def test_bilingual_summarization_service_end_to_end():
    """Verify unified bilingual service returns complete ComplaintSummaryStub."""
    text = (
        "ವೈಟ್‌ಫೀಲ್ಡ್ ಮುಖ್ಯ ರಸ್ತೆಯಲ್ಲಿ ಒಳಚರಂಡಿ ಪೈಪ್ ಒಡೆದು ಕೊಳಚೆ ನೀರು ರಸ್ತೆಯಲ್ಲಿ ಹರಿಯುತ್ತಿದೆ. "
        "ಕಳೆದ ನಾಲ್ಕು ದಿನಗಳಿಂದ ದುರ್ನಾತ ಬರುತ್ತಿದ್ದು ಪಾದಚಾರಿಗಳು ನಡೆದಾಡಲು ಸಾಧ್ಯವಿಲ್ಲ. "
        "ಬಿಬಿಎಂಪಿ ಅಧಿಕಾರಿಗಳು ತಕ್ಷಣ ಚರಂಡಿ ದುರಸ್ತಿ ಮಾಡಬೇಕು."
    )
    res = summarization_service.summarize(
        text=text,
        department="sanitation",
        category="sewage_problem",
        ward="84",
        area="Whitefield",
        urgency="high"
    )

    assert res.summary_en is not None
    assert "Sanitation" in res.summary_en
    assert "Whitefield" in res.summary_en
    assert "Ward 84" in res.summary_en
    assert "4 days" in res.summary_en

    # Long text produces Kannada summary
    assert res.summary_kn is not None
    assert "ಚರಂಡಿ" in res.summary_kn

    assert "textrank" in res.model_name
    assert res.model_version == "v1.0.0"
