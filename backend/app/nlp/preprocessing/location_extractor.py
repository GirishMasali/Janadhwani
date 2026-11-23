import re
from typing import Dict, List, Optional, Tuple
from pydantic import BaseModel


class ExtractedLocation(BaseModel):
    area_en: str
    area_kn: str
    ward_number: Optional[str] = None
    ward_name_en: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    confidence: float = 1.0
    matched_term: str = ""


# Reference gazetteer for Bengaluru BBMP wards and landmark localities
BENGALURU_LOCATIONS_GAZETTEER = [
    {
        "area_en": "Bellandur",
        "area_kn": "ಬೆಳ್ಳಂದೂರು",
        "ward_number": "150",
        "ward_name_en": "Ward 150 - Bellandur",
        "ward_name_kn": "ವಾರ್ಡ್ ೧೫೦ - ಬೆಳ್ಳಂದೂರು",
        "latitude": 12.9257,
        "longitude": 77.6766,
        "aliases": ["ಬೆಳ್ಳಂದೂರು", "ಬೆಳ್ಳಂದೂರಿನ", "ಬೆಳ್ಳಂದೂರಿಗೆ", "bellandur", "green glen layout", "bellandur lake"],
    },
    {
        "area_en": "HSR Layout",
        "area_kn": "ಎಚ್‌ಎಸ್‌ಆರ್ ಲೇಔಟ್",
        "ward_number": "174",
        "ward_name_en": "Ward 174 - HSR Layout",
        "ward_name_kn": "ವಾರ್ಡ್ ೧೭೪ - ಎಚ್‌ಎಸ್‌ಆರ್ ಲೇಔಟ್",
        "latitude": 12.9121,
        "longitude": 77.6446,
        "aliases": ["ಎಚ್‌ಎಸ್‌ಆರ್", "ಹೆಚ್‌ಎಸ್ಆರ್", "ಎಚ್‌ಎಸ್‌ಆರ್ ಲೇಔಟ್", "hsr", "hsr layout", "27th main hsr", "14th main hsr"],
    },
    {
        "area_en": "Varthur",
        "area_kn": "ವರ್ತೂರು",
        "ward_number": "149",
        "ward_name_en": "Ward 149 - Varthur",
        "ward_name_kn": "ವಾರ್ಡ್ ೧೪೯ - ವರ್ತೂರು",
        "latitude": 12.9389,
        "longitude": 77.7410,
        "aliases": ["ವರ್ತೂರು", "ವರ್ತೂರಿನ", "varthur", "varthur lake", "varthur road"],
    },
    {
        "area_en": "Domlur",
        "area_kn": "ದೊಮ್ಮಲೂರು",
        "ward_number": "112",
        "ward_name_en": "Ward 112 - Domlur",
        "ward_name_kn": "ವಾರ್ಡ್ ೧೧೨ - ದೊಮ್ಮಲೂರು",
        "latitude": 12.9609,
        "longitude": 77.6387,
        "aliases": ["ದೊಮ್ಮಲೂರು", "ದೊಮ್ಮಲೂರಿನ", "domlur", "domlur 2nd stage", "domlur flyover"],
    },
    {
        "area_en": "Doddanekkundi",
        "area_kn": "ದೊಡ್ಡನೆಕ್ಕುಂದಿ",
        "ward_number": "85",
        "ward_name_en": "Ward 85 - Doddanekkundi",
        "ward_name_kn": "ವಾರ್ಡ್ ೮೫ - ದೊಡ್ಡನೆಕ್ಕುಂದಿ",
        "latitude": 12.9719,
        "longitude": 77.6968,
        "aliases": ["ದೊಡ್ಡನೆಕ್ಕುಂದಿ", "ದೊಡ್ಡನೆಕ್ಕುಂದಿಯ", "doddanekkundi", "doddanekundi"],
    },
    {
        "area_en": "J.P. Nagar",
        "area_kn": "ಜೆ.ಪಿ. ನಗರ",
        "ward_number": "177",
        "ward_name_en": "Ward 177 - J.P. Nagar",
        "ward_name_kn": "ವಾರ್ಡ್ ೧೭೭ - ಜೆ.ಪಿ. ನಗರ",
        "latitude": 12.9063,
        "longitude": 77.5857,
        "aliases": ["ಜೆ.ಪಿ. ನಗರ", "ಜೆಪಿ ನಗರ", "ಜೆ ಪಿ ನಗರ", "jp nagar", "j.p. nagar", "sarakki"],
    },
    {
        "area_en": "Hemmigepura",
        "area_kn": "ಹೆಮ್ಮಿಗೆಪುರ",
        "ward_number": "198",
        "ward_name_en": "Ward 198 - Hemmigepura",
        "ward_name_kn": "ವಾರ್ಡ್ ೧೯೮ - ಹೆಮ್ಮಿಗೆಪುರ",
        "latitude": 12.8794,
        "longitude": 77.5186,
        "aliases": ["ಹೆಮ್ಮಿಗೆಪುರ", "ಹೆಮ್ಮಿಗೆಪುರದ", "hemmigepura"],
    },
    {
        "area_en": "Marathahalli",
        "area_kn": "ಮಾರತ್‌ಹಳ್ಳಿ",
        "ward_number": "85",
        "ward_name_en": "Ward 85 - Doddanekkundi",
        "ward_name_kn": "ವಾರ್ಡ್ ೮೫ - ದೊಡ್ಡನೆಕ್ಕುಂದಿ",
        "latitude": 12.9591,
        "longitude": 77.6974,
        "aliases": ["ಮಾರತ್‌ಹಳ್ಳಿ", "ಮಾರತ್ತಹಳ್ಳಿ", "ಮಾರತಹಳ್ಳಿ", "marathahalli", "marathalli"],
    },
    {
        "area_en": "Whitefield",
        "area_kn": "ವೈಟ್‌ಫೀಲ್ಡ್",
        "ward_number": "84",
        "ward_name_en": "Ward 84 - Hagadur",
        "ward_name_kn": "ವಾರ್ಡ್ ೮೪ - ಹಗಡೂರು",
        "latitude": 12.9698,
        "longitude": 77.7500,
        "aliases": ["ವೈಟ್‌ಫೀಲ್ಡ್", "ವೈಟ್ ಫೀಲ್ಡ್", "whitefield", "itpl"],
    },
    {
        "area_en": "Koramangala",
        "area_kn": "ಕೋರಮಂಗಲ",
        "ward_number": "151",
        "ward_name_en": "Ward 151 - Koramangala",
        "ward_name_kn": "ವಾರ್ಡ್ ೧೫೧ - ಕೋರಮಂಗಲ",
        "latitude": 12.9352,
        "longitude": 77.6245,
        "aliases": ["ಕೋರಮಂಗಲ", "ಕೋರಮಂಗಲದ", "koramangala"],
    },
    {
        "area_en": "Jayanagar",
        "area_kn": "ಜಯನಗರ",
        "ward_number": "153",
        "ward_name_en": "Ward 153 - Jayanagar",
        "ward_name_kn": "ವಾರ್ಡ್ ೧೫೩ - ಜಯನಗರ",
        "latitude": 12.9308,
        "longitude": 77.5838,
        "aliases": ["ಜಯನಗರ", "ಜಯನಗರದ", "ಜಯನಗರದಲ್ಲಿ", "ಜಯನಗರಕ್ಕೆ", "jayanagar", "jaya nagar", "jayanagara", "4th block jayanagar"],
    },
    {
        "area_en": "Rajajinagar",
        "area_kn": "ರಾಜಾಜಿನಗರ",
        "ward_number": "107",
        "ward_name_en": "Ward 107 - Rajajinagar",
        "ward_name_kn": "ವಾರ್ಡ್ ೧೦೭ - ರಾಜಾಜಿನಗರ",
        "latitude": 12.9982,
        "longitude": 77.5530,
        "aliases": ["ರಾಜಾಜಿನಗರ", "ರಾಜಾಜಿನಗರದ", "ರಾಜಾಜಿನಗರದಲ್ಲಿ", "ರಾಜಾಜಿನಗರಕ್ಕೆ", "rajajinagar", "rajaji nagar"],
    },
    {
        "area_en": "Malleshwaram",
        "area_kn": "ಮಲ್ಲೇಶ್ವರಂ",
        "ward_number": "65",
        "ward_name_en": "Ward 65 - Malleshwaram",
        "ward_name_kn": "ವಾರ್ಡ್ ೬೫ - ಮಲ್ಲೇಶ್ವರಂ",
        "latitude": 13.0031,
        "longitude": 77.5701,
        "aliases": ["ಮಲ್ಲೇಶ್ವರಂ", "ಮಲ್ಲೇಶ್ವರ", "ಮಲ್ಲೇಶ್ವರದ", "ಮಲ್ಲೇಶ್ವರದಲ್ಲಿ", "malleshwaram", "malleswaram", "malleswaram 8th cross"],
    },
    {
        "area_en": "Indiranagar",
        "area_kn": "ಇಂದಿರಾನಗರ",
        "ward_number": "114",
        "ward_name_en": "Ward 114 - Indiranagar",
        "ward_name_kn": "ವಾರ್ಡ್ ೧೧೪ - ಇಂದಿರಾನಗರ",
        "latitude": 12.9784,
        "longitude": 77.6408,
        "aliases": ["ಇಂದಿರಾನಗರ", "ಇಂದಿರಾನಗರದ", "ಇಂದಿರಾನಗರದಲ್ಲಿ", "indiranagar", "indira nagar", "100 ft road"],
    },
    {
        "area_en": "Shivajinagar",
        "area_kn": "ಶಿವಾಜಿನಗರ",
        "ward_number": "92",
        "ward_name_en": "Ward 92 - Shivajinagar",
        "ward_name_kn": "ವಾರ್ಡ್ ೯೨ - ಶಿವಾಜಿನಗರ",
        "latitude": 12.9857,
        "longitude": 77.6057,
        "aliases": ["ಶಿವಾಜಿನಗರ", "ಶಿವಾಜಿನಗರದ", "ಶಿವಾಜಿನಗರದಲ್ಲಿ", "shivajinagar", "shivaji nagar", "russell market"],
    },
    {
        "area_en": "Hebbal",
        "area_kn": "ಹೆಬ್ಬಾಳ",
        "ward_number": "21",
        "ward_name_en": "Ward 21 - Hebbal",
        "ward_name_kn": "ವಾರ್ಡ್ ೨೧ - ಹೆಬ್ಬಾಳ",
        "latitude": 13.0358,
        "longitude": 77.5970,
        "aliases": ["ಹೆಬ್ಬಾಳ", "ಹೆಬ್ಬಾಳದ", "ಹೆಬ್ಬಾಳದಲ್ಲಿ", "hebbal", "hebbala", "hebbal flyover"],
    },
    {
        "area_en": "Yelahanka",
        "area_kn": "ಯಲಹಂಕ",
        "ward_number": "4",
        "ward_name_en": "Ward 4 - Yelahanka",
        "ward_name_kn": "ವಾರ್ಡ್ ೪ - ಯಲಹಂಕ",
        "latitude": 13.1007,
        "longitude": 77.5963,
        "aliases": ["ಯಲಹಂಕ", "ಯಲಹಂಕದ", "ಯಲಹಂಕದಲ್ಲಿ", "yelahanka", "yelahanka new town"],
    },
    {
        "area_en": "BTM Layout",
        "area_kn": "ಬಿಟಿಎಂ ಲೇಔಟ್",
        "ward_number": "176",
        "ward_name_en": "Ward 176 - BTM Layout",
        "ward_name_kn": "ವಾರ್ಡ್ ೧೭೬ - ಬಿಟಿಎಂ ಲೇಔಟ್",
        "latitude": 12.9166,
        "longitude": 77.6101,
        "aliases": ["ಬಿಟಿಎಂ", "ಬಿಟಿಎಂ ಲೇಔಟ್", "ಬಿ ಟಿ ಎಂ", "btm", "btm layout"],
    },
    {
        "area_en": "Banashankari",
        "area_kn": "ಬನಶಂಕರಿ",
        "ward_number": "180",
        "ward_name_en": "Ward 180 - Banashankari",
        "ward_name_kn": "ವಾರ್ಡ್ ೧೮೦ - ಬನಶಂಕರಿ",
        "latitude": 12.9152,
        "longitude": 77.5736,
        "aliases": ["ಬನಶಂಕರಿ", "ಬನಶಂಕರಿಯ", "ಬನಶಂಕರಿ ೨ನೇ ಹಂತ", "banashankari", "bsk"],
    },
    {
        "area_en": "Basavanagudi",
        "area_kn": "ಬಸವನಗುಡಿ",
        "ward_number": "154",
        "ward_name_en": "Ward 154 - Basavanagudi",
        "ward_name_kn": "ವಾರ್ಡ್ ೧೫೪ - ಬಸವನಗುಡಿ",
        "latitude": 12.9432,
        "longitude": 77.5739,
        "aliases": ["ಬಸವನಗುಡಿ", "ಬಸವನಗುಡಿಯ", "ಬಸವನಗುಡಿಯಲ್ಲಿ", "basavanagudi", "gandhi bazaar"],
    },
]


class KannadaLocationExtractor:
    """
    Extracts Bengaluru municipal areas, ward numbers, and spatial centroids
    directly from authentic Kannada grievance text and metadata.
    """

    def __init__(self):
        self.gazetteer = BENGALURU_LOCATIONS_GAZETTEER
        # Compile case-insensitive search patterns with Kannada inflection handling
        self._compiled_patterns: List[Tuple[re.Pattern, Dict]] = []
        for entry in self.gazetteer:
            patterns_for_entry = []
            for alias in entry["aliases"]:
                escaped = re.escape(alias)
                # If alias contains Kannada Unicode characters
                if re.search(r"[\u0C80-\u0CFF]", alias):
                    # Match Kannada stem with optional virama/matras and locative/genitive/dative suffixes
                    # and ensure boundary by negative lookahead on further Kannada letters
                    p = re.compile(escaped + r"(?:[್ಾ-ೌ]*)(?:ನಲ್ಲಿ|ಯಲ್ಲಿ|ಯಿಂದ|ಗೆ|ಕ್ಕೆ|ದ|ರ|ರಲ್ಲಿ|ಯನ್ನು|ಹತ್ತಿರ|ಬಳಿ)?(?![ಀ-೿])", re.IGNORECASE)
                else:
                    p = re.compile(r"\b" + escaped + r"\b", re.IGNORECASE)
                patterns_for_entry.append(p)
            self._compiled_patterns.append((patterns_for_entry, entry))

    def extract_from_text(self, text: str) -> Optional[ExtractedLocation]:
        """
        Extract the most specific locality and ward from Kannada text.
        """
        if not text or not text.strip():
            return None

        for pattern_list, entry in self._compiled_patterns:
            for pattern in pattern_list:
                match = pattern.search(text)
                if match:
                    return ExtractedLocation(
                        area_en=entry["area_en"],
                        area_kn=entry["area_kn"],
                        ward_number=entry["ward_number"],
                        ward_name_en=entry["ward_name_en"],
                        latitude=entry["latitude"],
                        longitude=entry["longitude"],
                        confidence=0.95,
                        matched_term=match.group(0),
                    )

        # Check for explicit GPS coordinate mention (lat, lon) e.g., "12.9257, 77.6766"
        coord_match = re.search(r"(\b1[2-3]\.\d{3,6}\b)[,\s]+(\b7[6-8]\.\d{3,6}\b)", text)
        if coord_match:
            lat = float(coord_match.group(1))
            lon = float(coord_match.group(2))
            return ExtractedLocation(
                area_en="GPS Location",
                area_kn="ಜಿಪಿಎಸ್ ಸ್ಥಳ",
                latitude=lat,
                longitude=lon,
                confidence=0.99,
                matched_term=coord_match.group(0),
            )

        return None

    def resolve_ward_metadata(self, ward_str: Optional[str], area_str: Optional[str]) -> Tuple[Optional[str], Optional[float], Optional[float]]:
        """
        Resolves ward number and spatial coordinates from user inputs.
        """
        query = f"{ward_str or ''} {area_str or ''}".strip().lower()
        if not query:
            return None, None, None

        for entry in self.gazetteer:
            if entry["ward_number"] and entry["ward_number"] in query:
                return entry["ward_name_en"], entry["latitude"], entry["longitude"]
            for alias in entry["aliases"]:
                if alias in query:
                    return entry["ward_name_en"], entry["latitude"], entry["longitude"]

        return ward_str, None, None


# Global singleton
kannada_location_extractor = KannadaLocationExtractor()
