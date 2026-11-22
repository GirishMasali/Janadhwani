from typing import List, Set

# Pure grammatical particles, auxiliary conjunctions, and general pronouns in Kannada.
# CAUTION: Civic grievance keywords, negations, and problem terms MUST NOT be in this set.
KANNADA_GRAMMATICAL_STOPWORDS: Set[str] = {
    # Conjunctions & Connectors
    "ಮತ್ತು", "ಹಾಗೂ", "ಆದರೆ", "ಅಥವಾ", "ಆದ್ದರಿಂದ", "ಆದಾಗ್ಯೂ", "ಏಕೆಂದರೆ",
    "ಹಾಗಾಗಿ", "ಆದ್ದರಿಂದಾಗಿ", "ಆದರೆ", "ಬದಲು", "ಹಾಗೆಯೇ", "ಜೊತೆಗೆ",

    # Demonstrative & Relative Pronouns
    "ಈ", "ಆ", "ಯಾವ", "ಯಾರು", "ಏನು", "ಎಲ್ಲಿ", "ಹೇಗೆ", "ಯಾವಾಗ", "ಎಷ್ಟು",
    "ಅದು", "ಇದು", "ಅವರು", "ಇವರು", "ನಾವು", "ನೀವು", "ನನ್ನ", "ನಿಮ್ಮ", "ತಮ್ಮ", "ಅವರ", "ಇವರ",

    # Prepositions & Postpositional Case Particles
    "ಬಗ್ಗೆ", "ಕುರಿತು", "ಮೇಲೆ", "ಕೆಳಗೆ", "ಮುಂದೆ", "ಹಿಂದೆ", "ಒಳಗೆ", "ಹೊರಗೆ",
    "ಮೂಲಕ", "ಕಡೆಯಿಂದ", "ಸಲುವಾಗಿ", "ನಡುವೆ", "ಮಟ್ಟಿಗೆ",

    # Modal & Copula Adverbs (Non-negative)
    "ಮಾತ್ರ", "ಕೂಡ", "ಸಹ", "ಇನ್ನು", "ಈಗ", "ಆಗ", "ಮುಂಚೆ", "ನಂತರ", "ಬಳಿಕ",
    "ಎಂದು", "ಎಂಬ", "ಎಂಬುದು", "ರೀತಿ", "ತರಹ", "ಬಗ್ಗೆ", "ಬಗೆಗೆ"
}

# Protected civic grievance keywords that MUST NEVER be removed as stopwords.
# These include negations, state descriptors, duration indicators, and issue nouns.
PROTECTED_GRIEVANCE_KEYWORDS: Set[str] = {
    # Negations (vital for grievance sentiment)
    "ಇಲ್ಲ", "ಇಲ್ಲವೇ", "ಇಲ್ಲದೆ", "ಆಗಿಲ್ಲ", "ಆಗುತ್ತಿಲ್ಲ", "ಬರುತ್ತಿಲ್ಲ", "ಕೊಡುತ್ತಿಲ್ಲ",
    "ಮಾಡುತ್ತಿಲ್ಲ", "ಸಿಗುತ್ತಿಲ್ಲ", "ನಡೆಯುತ್ತಿಲ್ಲ", "ಉಳಿದಿಲ್ಲ", "ಕಾಣುತ್ತಿಲ್ಲ",

    # Issue & Damage Descriptors
    "ಕೆಟ್ಟಿದೆ", "ಹಾಳಾಗಿದೆ", "ಮುರಿದಿದೆ", "ಒಡೆದಿದೆ", "ಸೋರುತ್ತಿದೆ", "ಉಕ್ಕಿ", "ತುಂಬಿದೆ",
    "ಬಿದ್ದಿದೆ", "ಕತ್ತಲೆ", "ವಾಸನೆ", "ದುರ್ನಾತ", "ಅಪಾಯ", "ಅಪಘಾತ",

    # Civic Domain Core Entities
    "ನೀರು", "ವಿದ್ಯುತ್", "ಕರಂಟ್", "ರಸ್ತೆ", "ಕಸ", "ಚರಂಡಿ", "ದೀಪ", "ಬೀದಿ", "ಬಸ್",
    "ಟ್ರಾನ್ಸ್‌ಫಾರ್ಮರ್", "ಮೀಟರ್", "ಪೈಪ್", "ಗುಂಡಿ", "ಶೌಚಾಲಯ", "ಕಂಬ",

    # Urgency & Request Indicators
    "ತುರ್ತು", "ಬೇಗ", "ಕೂಡಲೇ", "ದಯವಿಟ್ಟು", "ಸಮಸ್ಯೆ", "ದೂರು", "ಪರಿಹಾರ", "ಕ್ರಮ", "ಸಹಾಯ"
}


def get_kannada_stopwords(preserve_negations: bool = True) -> Set[str]:
    """Returns the set of active Kannada stopwords.

    If preserve_negations is True (default), all protected grievance terms are guaranteed
    to be excluded from the returned stopword set.
    """
    if preserve_negations:
        return KANNADA_GRAMMATICAL_STOPWORDS - PROTECTED_GRIEVANCE_KEYWORDS
    return KANNADA_GRAMMATICAL_STOPWORDS


def filter_stopwords(
    tokens: List[str],
    preserve_negations: bool = True
) -> List[str]:
    """Filters out purely grammatical stopwords from a list of Kannada tokens.

    Preserves critical civic grievance signals, negations, and domain entities.
    """
    stopwords = get_kannada_stopwords(preserve_negations=preserve_negations)
    return [t for t in tokens if t not in stopwords]
