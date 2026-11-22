"""
JANADHWANI English Structured Summarizer
Generates concise, factual executive briefs in English for municipal administrators.
Grounded strictly in extracted civic entities, temporal duration, and severity markers.
Zero hallucination by architectural design.
"""

import re
from typing import Dict, Any, Optional

KANNADA_DIGIT_MAP = {
    "೦": "0", "೧": "1", "೨": "2", "೩": "3", "೪": "4",
    "೫": "5", "೬": "6", "೭": "7", "೮": "8", "೯": "9"
}

KANNADA_NUMERAL_MAP = {
    "ಒಂದು": "1", "ಎರಡು": "2", "ಮೂರು": "3", "ನಾಲ್ಕು": "4", "ಐದು": "5",
    "ಆರು": "6", "ಏಳು": "7", "ಎಂಟು": "8", "ಒಂಬತ್ತು": "9", "ಹತ್ತು": "10",
    "ಹದಿನೈದು": "15", "ಇಪ್ಪತ್ತು": "20", "ತಿಂಗಳು": "month", "ತಿಂಗಳಿನಿಂದ": "1 month",
    "ವಾರದಿಂದ": "1 week", "ವಾರಗಳಿಂದ": "several weeks", "ವರ್ಷದಿಂದ": "1 year"
}

DEPARTMENT_DISPLAY = {
    "water_supply": "Water Supply (BWSSB)",
    "electricity": "Electricity (BESCOM)",
    "roads": "Roads & Infrastructure",
    "sanitation": "Sanitation & Solid Waste (BBMP)",
    "street_lights": "Street Lighting",
    "public_transport": "Public Transport (BMTC)",
    "other": "Civic Administration"
}

CATEGORY_DISPLAY = {
    "no_supply": "Drinking Water Supply Stoppage",
    "pipeline_leakage": "Pipeline Leakage & Water Wastage",
    "contamination": "Contaminated Drinking Water",
    "low_pressure": "Low Water Pressure",
    "power_outage": "Prolonged Power Outage",
    "transformer_issue": "Transformer Malfunction / Sparking",
    "meter_issue": "Faulty Electric Meter",
    "pothole": "Deep Road Potholes",
    "damaged_road": "Damaged Road Surface",
    "road_blockage": "Complete Road Obstruction",
    "drainage_issue": "Drainage Overflow & Waterlogging",
    "garbage_accumulation": "Uncollected Garbage Accumulation",
    "waste_collection_problem": "Waste Collection Irregularity",
    "public_toilet_issue": "Unsanitary Public Toilet",
    "sewage_problem": "Hazardous Sewage Overflow",
    "light_not_working": "Non-functional Street Light",
    "multiple_lights_not_working": "Multiple Street Lights Inactive",
    "damaged_pole": "Damaged Electrical/Light Pole",
    "poor_illumination": "Inadequate Street Illumination",
    "bus_delay": "BMTC Bus Schedule Delay",
    "bus_availability": "Inadequate Bus Frequency",
    "bus_stop_issue": "Damaged Bus Shelter",
    "overcrowding": "Severe Transit Overcrowding",
    "general": "General Public Grievance"
}


class EnglishStructuredSummarizer:
    """Extracts factual grievance parameters and generates clean English administrative briefs."""

    def extract_duration(self, text: str) -> Optional[str]:
        """Extracts temporal duration from Kannada phrases (e.g. 'ಕಳೆದ ೩ ದಿನಗಳಿಂದ' -> '3 day(s)')."""
        # Normalize Kannada numerals (೦-೯ -> 0-9)
        norm_text = text
        for kn_digit, en_digit in KANNADA_DIGIT_MAP.items():
            norm_text = norm_text.replace(kn_digit, en_digit)

        # Match digits + days/weeks/months
        m1 = re.search(r"(\d+)\s*(ದಿನ|ವಾರ|ತಿಂಗಳು|ವರ್ಷ)", norm_text)
        if m1:
            qty, unit_kn = m1.group(1), m1.group(2)
            if qty == "1":
                unit_en = "day" if "ದಿನ" in unit_kn else ("week" if "ವಾರ" in unit_kn else "month")
            else:
                unit_en = "days" if "ದಿನ" in unit_kn else ("weeks" if "ವಾರ" in unit_kn else "months")
            return f"{qty} {unit_en}"

        # Match Kannada word numbers (e.g. ಮೂರು ದಿನಗಳಿಂದ)
        for kn_word, digit in KANNADA_NUMERAL_MAP.items():
            if re.search(rf"{kn_word}\s*ದಿನ", text):
                unit_en = "day" if digit == "1" else "days"
                return f"{digit} {unit_en}"
            if re.search(rf"{kn_word}\s*ವಾರ", text):
                unit_en = "week" if digit == "1" else "weeks"
                return f"{digit} {unit_en}"
            if re.search(rf"{kn_word}\s*ತಿಂಗಳು", text):
                unit_en = "month" if digit == "1" else "months"
                return f"{digit} {unit_en}"

        if "ವಾರದಿಂದ" in text:
            return "1 week"
        if "ತಿಂಗಳಿಂದ" in text:
            return "1 month"
        return None

    def extract_impact(self, text: str) -> Optional[str]:
        """Extracts civic impact and public safety risks mentioned in text."""
        if re.search(r"ಬೆಂಕಿ|ಕಿಡಿ|ಸ್ಪಾರ್ಕ್|ಸ್ಫೋಟ", text):
            return "imminent fire and explosion hazard"
        if re.search(r"ವೈರ್|ತಂತಿ|ಶಾಕ್", text):
            return "exposed high-voltage electrical shock risk"
        if re.search(r"ಅಪಘಾತ", text):
            return "high accident risk for motorists and pedestrians"
        if re.search(r"ಕಲುಷಿತ|ವಾಂತಿ|ಭೇದಿ|ಆಸ್ಪತ್ರೆ", text):
            return "public health illness and contamination risk"
        if re.search(r"ದುರ್ನಾತ|ಗಬ್ಬು", text):
            return "severe foul odor affecting surrounding residents"
        if re.search(r"ಕತ್ತಲು|ಕಳ್ಳತನ", text):
            return "blackout causing citizen safety and theft concerns"
        if re.search(r"ಸಂಚಾರ ಬಂದ್|ರಸ್ತೆ ಬಂದ್|ಮರ ಬಿದ್ದು", text):
            return "arterial thoroughfare and emergency vehicle obstruction"
        if re.search(r"ಶಾಲೆಗೆ|ಮಕ್ಕಳಿಗೆ", text):
            return "disruption to school children and commuters"
        if re.search(r"ಕುಡಿಯಲು ನೀರಿಲ್ಲ|ತೀವ್ರ ತೊಂದರೆ", text):
            return "acute domestic water shortage"
        return None

    def summarize(
        self,
        text: str,
        department: Optional[str] = None,
        category: Optional[str] = None,
        ward: Optional[str] = None,
        area: Optional[str] = None,
        urgency: Optional[str] = None
    ) -> str:
        """Constructs a deterministic, factual executive summary in English."""
        dept_name = DEPARTMENT_DISPLAY.get(department, "Civic Issue") if department else "Civic Grievance"
        cat_name = CATEGORY_DISPLAY.get(category, category.replace("_", " ").title() if category else "General Issue")

        duration = self.extract_duration(text)
        impact = self.extract_impact(text)

        # Build location string
        loc_parts = []
        if area:
            loc_parts.append(str(area).strip())
        if ward:
            loc_parts.append(f"Ward {ward}".strip())
        location_str = f" in {', '.join(loc_parts)}" if loc_parts else ""

        # Compose brief
        summary_sentence = f"{dept_name}: {cat_name} reported{location_str}."

        extra_details = []
        if duration:
            extra_details.append(f"Ongoing for {duration}")
        if impact:
            extra_details.append(f"resulting in {impact}")
        elif urgency in ["high", "critical"]:
            extra_details.append(f"marked as {urgency.upper()} priority for immediate field inspection")

        if extra_details:
            summary_sentence += f" {' and '.join(extra_details).capitalize()}."

        return summary_sentence


# Singleton instance
english_summarizer = EnglishStructuredSummarizer()
