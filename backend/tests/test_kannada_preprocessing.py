import pytest
from backend.app.nlp.preprocessing import (
    PREPROCESSING_VERSION,
    KannadaTokenizer,
    clean_punctuation,
    filter_stopwords,
    get_kannada_stopwords,
    kannada_pipeline,
    normalize_kannada_digits,
    normalize_kannada_text,
    normalize_repeated_characters,
    normalize_unicode,
    normalize_zero_width_chars,
)


def test_unicode_nfc_normalization():
    """Verify that decomposed Unicode forms are normalized to canonical NFC form."""
    text = "ಕನ್ನಡ"
    normalized = normalize_unicode(text)
    assert normalized == "ಕನ್ನಡ"
    assert len(normalized) == len(text)


def test_zero_width_character_sanitization():
    """Verify that orphan zero-width joiners and non-joiners are safely cleaned."""
    # Orphan ZWJ and ZWNJ at boundary or without halant
    text_with_zw = "\u200Dನಮ್ಮ\u200C ಬಡಾವಣೆ\u200D"
    cleaned = normalize_zero_width_chars(text_with_zw)
    assert "\u200D" not in cleaned
    assert "\u200C" not in cleaned
    assert cleaned == "ನಮ್ಮ ಬಡಾವಣೆ"

    # Legitimate conjunct preceded by virama \u0CCD is preserved if meaningful
    legit = "ಕ್\u200Dಷ"
    assert "ಕ್" in normalize_zero_width_chars(legit)


def test_kannada_digit_normalization():
    """Verify Kannada numerals (೦-೯) are mapped to Arabic numerals (0-9)."""
    text = "ವಾರ್ಡ್ ೧೫೩, ಬ್ಲಾಕ್ ೪, ರಸ್ತೆ ೯"
    result = normalize_kannada_digits(text)
    assert result == "ವಾರ್ಡ್ 153, ಬ್ಲಾಕ್ 4, ರಸ್ತೆ 9"


def test_repeated_character_normalization():
    """Verify elongated vowels or repeated characters are collapsed to maximum 2."""
    text1 = "ಬಹಳಾಾಾಾ ಕೆಟ್ಟಿದೆ"
    res1 = normalize_repeated_characters(text1)
    assert res1 == "ಬಹಳಾಾ ಕೆಟ್ಟಿದೆ"

    text2 = "ನೀರು ಬರುತ್ತಿಲ್ಲಲ್ಲಲ್ಲ"
    res2 = normalize_repeated_characters(text2)
    assert res2 == "ನೀರು ಬರುತ್ತಿಲ್ಲಲ್ಲ"


def test_whitespace_and_punctuation_handling():
    """Verify multiple spaces, tabs, newlines, and punctuation are normalized."""
    text = "  ನಮ್ಮ   ರಸ್ತೆಯಲ್ಲಿ    ಗುಂಡಿ ಬಿದ್ದಿದೆ! \n\n ದಯವಿಟ್ಟು ಪರಿಹರಿಸಿ...  "
    norm = normalize_kannada_text(text)
    assert "   " not in norm
    assert "\n" not in norm
    assert norm.startswith("ನಮ್ಮ ರಸ್ತೆಯಲ್ಲಿ")

    punct_cleaned = clean_punctuation("ರಸ್ತೆ, ಚರಂಡಿ; ದೀಪ? ಎಲ್ಲವೂ ಹಾಳಾಗಿದೆ!")
    assert "," not in punct_cleaned
    assert ";" not in punct_cleaned
    assert "?" not in punct_cleaned
    assert "!" not in punct_cleaned


def test_kannada_word_tokenization():
    """Verify word tokenization on complex Kannada sentences with compound terms."""
    tokenizer = KannadaTokenizer()

    sentence = "ಜಯನಗರದ 4ನೇ-ಬ್ಲಾಕ್‌ನಲ್ಲಿ ಕುಡಿಯುವ ನೀರಿನ ಪೈಪ್‌ಲೈನ್ ಸೋರಿಕೆಯಾಗುತ್ತಿದೆ."
    tokens = tokenizer.tokenize_words(sentence)

    assert "ಜಯನಗರದ" in tokens
    assert "4ನೇ-ಬ್ಲಾಕ್‌ನಲ್ಲಿ" in tokens
    assert "ಕುಡಿಯುವ" in tokens
    assert "ನೀರಿನ" in tokens
    assert "ಪೈಪ್‌ಲೈನ್" in tokens
    assert "ಸೋರಿಕೆಯಾಗುತ್ತಿದೆ" in tokens
    assert len(tokens) == 6


def test_kannada_sentence_tokenization():
    """Verify sentence tokenization with periods, question marks, and Indic dandas."""
    tokenizer = KannadaTokenizer()

    passage = (
        "ನಮ್ಮ ಬಡಾವಣೆಯಲ್ಲಿ ಕಳೆದ ಒಂದು ವಾರದಿಂದ ಬೀದಿ ದೀಪಗಳು ಬೆಳಗುತ್ತಿಲ್ಲ. "
        "ರಾತ್ರಿಯ ವೇಳೆ ಸಂಚರಿಸಲು ತುಂಬಾ ಭಯವಾಗುತ್ತಿದೆ! "
        "ದಯವಿಟ್ಟು ಶೀಘ್ರವೇ ದುರಸ್ತಿ ಮಾಡುವಿರಾ? "
        "ಇದು ಸಾರ್ವಜನಿಕ ಸುರಕ್ಷತೆಯ ಪ್ರಶ್ನೆಯಾಗಿದೆ।"
    )
    sentences = tokenizer.tokenize_sentences(passage)

    assert len(sentences) == 4
    assert sentences[0] == "ನಮ್ಮ ಬಡಾವಣೆಯಲ್ಲಿ ಕಳೆದ ಒಂದು ವಾರದಿಂದ ಬೀದಿ ದೀಪಗಳು ಬೆಳಗುತ್ತಿಲ್ಲ"
    assert sentences[1] == "ರಾತ್ರಿಯ ವೇಳೆ ಸಂಚರಿಸಲು ತುಂಬಾ ಭಯವಾಗುತ್ತಿದೆ"
    assert sentences[2] == "ದಯವಿಟ್ಟು ಶೀಘ್ರವೇ ದುರಸ್ತಿ ಮಾಡುವಿರಾ"
    assert sentences[3] == "ಇದು ಸಾರ್ವಜನಿಕ ಸುರಕ್ಷತೆಯ ಪ್ರಶ್ನೆಯಾಗಿದೆ"


def test_stopword_preservation_of_negations():
    """CRITICAL RULE: Negations and civic problem words must NEVER be removed as stopwords."""
    all_stops = get_kannada_stopwords(preserve_negations=True)

    # Grammatical words SHOULD be in stopwords
    assert "ಮತ್ತು" in all_stops
    assert "ಹಾಗೂ" in all_stops
    assert "ಆದರೆ" in all_stops
    assert "ಅಥವಾ" in all_stops

    # Grievance negations MUST NOT be in stopwords
    assert "ಇಲ್ಲ" not in all_stops
    assert "ಬರುತ್ತಿಲ್ಲ" not in all_stops
    assert "ಆಗುತ್ತಿಲ್ಲ" not in all_stops
    assert "ಕೆಟ್ಟಿದೆ" not in all_stops
    assert "ಸಮಸ್ಯೆ" not in all_stops
    assert "ನೀರು" not in all_stops
    assert "ವಿದ್ಯುತ್" not in all_stops

    # Test filtering behavior on real grievance phrase
    tokens = ["ನಮ್ಮ", "ಮನೆಯಲ್ಲಿ", "ಮತ್ತು", "ಬಡಾವಣೆಯಲ್ಲಿ", "ನೀರು", "ಬರುತ್ತಿಲ್ಲ"]
    filtered = filter_stopwords(tokens, preserve_negations=True)

    assert "ಮತ್ತು" not in filtered  # Grammatical stopword removed
    assert "ನೀರು" in filtered        # Civic entity preserved
    assert "ಬರುತ್ತಿಲ್ಲ" in filtered   # Negation preserved!


def test_full_preprocessing_pipeline_real_grievances():
    """Verify the end-to-end preprocessing pipeline on real Kannada grievance scenarios."""
    scenarios = [
        {
            "dept": "water_supply",
            "text": "ನಮ್ಮ ಬಡಾವಣೆಯಲ್ಲಿ ಕಳೆದ ೪ ದಿನಗಳಿಂದ ಕುಡಿಯುವ ನೀರು ಸರಬರಾಜು ಇಲ್ಲ."
        },
        {
            "dept": "roads",
            "text": "ಮುಖ್ಯ ರಸ್ತೆಯಲ್ಲಿ ಆಳವಾದ ಗುಂಡಿಗಳು ಬಿದ್ದಿವೆ, ಅಪಘಾತವಾಗುವ ಸಂಭವವಿದೆ."
        },
        {
            "dept": "electricity",
            "text": "ಟ್ರಾನ್ಸ್‌ಫಾರ್ಮರ್ ಕೆಟ್ಟು ಹೋಗಿದೆ, ವಿದ್ಯುತ್ ಕಡಿತದಿಂದ ವಿದ್ಯಾರ್ಥಿಗಳಿಗೆ ತೊಂದರೆಯಾಗಿದೆ."
        },
        {
            "dept": "sanitation",
            "text": "ಕಸದ ತೊಟ್ಟಿ ತುಂಬಿ ರಸ್ತೆಯಲ್ಲೆಲ್ಲಾ ತ್ಯಾಜ್ಯ ಹರಡಿದೆ, ತಕ್ಷಣ ಸ್ವಚ್ಛಗೊಳಿಸಿ."
        },
        {
            "dept": "street_lights",
            "text": "ಕಳೆದ ೧ ವಾರದಿಂದ ೧೫೩ನೇ ವಾರ್ಡ್‌ನಲ್ಲಿ ಬೀದಿ ದೀಪಗಳು ಉರಿಯುತ್ತಿಲ್ಲ."
        }
    ]

    for item in scenarios:
        output = kannada_pipeline.preprocess(item["text"])

        assert output.preprocessing_version == PREPROCESSING_VERSION
        assert output.original_text == item["text"]
        assert len(output.tokens) > 0
        assert len(output.sentences) >= 1
        assert output.char_count > 0
        assert output.word_count == len(output.tokens)

        # Check numeral conversion (೪ -> 4, ೧ -> 1)
        if "೪" in item["text"]:
            assert "4" in output.normalized_text
        if "೧" in item["text"]:
            assert "1" in output.normalized_text

        # Verify model input text generation
        model_input = kannada_pipeline.get_model_input_text(item["text"])
        assert isinstance(model_input, str)
        assert len(model_input) > 0


def test_storage_cleaning_preserves_original_verbatim():
    """Verify that storage cleaning preserves original citizen Kannada text verbatim."""
    raw = "  ನಮ್ಮ ರಸ್ತೆಯಲ್ಲಿ ಬೀದಿ ದೀಪಗಳು ಉರಿಯುತ್ತಿಲ್ಲ!  \n"
    stored = kannada_pipeline.storage_clean(raw)

    assert stored == "ನಮ್ಮ ರಸ್ತೆಯಲ್ಲಿ ಬೀದಿ ದೀಪಗಳು ಉರಿಯುತ್ತಿಲ್ಲ!"
    # Original letters, punctuation, and wording are preserved intact
    assert "ಉರಿಯುತ್ತಿಲ್ಲ!" in stored
