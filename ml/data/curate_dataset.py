"""
JANADHWANI Academic Kannada Public Grievance Dataset Generator
Generates a manually authored, high-fidelity academic dataset of Kannada civic grievances
covering 7 departments, 24 categories, and 4 urgency tiers with realistic municipal contexts.

Marked strictly as: Demo/Sample Data / Manually Authored Academic Dataset.
"""

import json
import os
import random
import uuid
import pandas as pd
from sklearn.model_selection import train_test_split

# Fixed seed for deterministic, reproducible splits
RANDOM_SEED = 42

DEPARTMENTS = [
    "water_supply",
    "electricity",
    "roads",
    "sanitation",
    "street_lights",
    "public_transport",
    "other"
]

CATEGORIES_BY_DEPT = {
    "water_supply": ["no_supply", "pipeline_leakage", "contamination", "low_pressure"],
    "electricity": ["power_outage", "transformer_issue", "meter_issue"],
    "roads": ["pothole", "damaged_road", "road_blockage", "drainage_issue"],
    "sanitation": ["garbage_accumulation", "waste_collection_problem", "public_toilet_issue", "sewage_problem"],
    "street_lights": ["light_not_working", "multiple_lights_not_working", "damaged_pole", "poor_illumination"],
    "public_transport": ["bus_delay", "bus_availability", "bus_stop_issue", "overcrowding"],
    "other": ["general_complaint"]
}

LOCATIONS = [
    "Jayanagar", "Malleshwaram", "Indiranagar", "Rajajinagar", "Koramangala",
    "Hebbal", "Whitefield", "Basavanagudi", "Yelahanka", "Vijayanagar",
    "Shivajinagar", "BTM Layout", "Banashankari", "HSR Layout", "Yeshwanthpur"
]

# Base handcrafted authentic Kannada complaints representing diverse real-world municipal scenarios
AUTHORED_COMPLAINTS = [
    # --- WATER SUPPLY (no_supply) ---
    {
        "text": "ನಮ್ಮ ಜಯನಗರ 4ನೇ ಬ್ಲಾಕ್‌ನಲ್ಲಿ ಕಳೆದ ಮೂರು ದಿನಗಳಿಂದ ಕುಡಿಯುವ ನೀರು ಸರಬರಾಜು ಸಂಪೂರ್ಣವಾಗಿ ನಿಂತುಹೋಗಿದೆ. ಮನೆಯಲ್ಲಿ ದಿನಬಳಕೆಗೆ ನೀರಿಲ್ಲದೆ ಪರದಾಡುತ್ತಿದ್ದೇವೆ.",
        "department": "water_supply", "category": "no_supply", "urgency": "high", "location": "Jayanagar", "duration": "3 days"
    },
    {
        "text": "ಮಲ್ಲೇಶ್ವರಂ 7ನೇ ಕ್ರಾಸ್‌ನಲ್ಲಿ ಇವತ್ತು ಬೆಳಗ್ಗೆಯಿಂದ ಕಾವೇರಿ ನೀರು ಬಂದಿಲ್ಲ. ಯಾವುದೇ ಮುನ್ಸೂಚನೆ ನೀಡದೆ ನೀರು ಸ್ಥಗಿತಗೊಳಿಸಲಾಗಿದೆ.",
        "department": "water_supply", "category": "no_supply", "urgency": "medium", "location": "Malleshwaram", "duration": "1 day"
    },
    {
        "text": "ಕಳೆದ ಒಂದು ವಾರದಿಂದ ನಮ್ಮ ಬಡಾವಣೆಯಲ್ಲಿ ಕುಡಿಯುವ ನೀರು ಬಿಟ್ಟಿಲ್ಲ. ಟ್ಯಾಂಕರ್ ನೀರನ್ನು ದುಬಾರಿ ಬೆಲೆಗೆ ಕೊಳ್ಳುವಂತಾಗಿದೆ, ದಯವಿಟ್ಟು ಪರಿಶೀಲಿಸಿ.",
        "department": "water_supply", "category": "no_supply", "urgency": "high", "location": "Rajajinagar", "duration": "1 week"
    },
    {
        "text": "ಕೋರಮಂಗಲ 5ನೇ ಬ್ಲಾಕ್ ನಿವಾಸಿಗಳಿಗೆ ಕಳೆದ 5 ದಿನಗಳಿಂದ ಪೈಪ್‌ಲೈನ್ ನೀರು ಪೂರೈಕೆಯಾಗುತ್ತಿಲ್ಲ. ವೃದ್ಧರು ಮತ್ತು ಮಕ್ಕಳಿಗೆ ತುಂಬಾ ತೊಂದರೆಯಾಗುತ್ತಿದೆ.",
        "department": "water_supply", "category": "no_supply", "urgency": "critical", "location": "Koramangala", "duration": "5 days"
    },
    {
        "text": "ಇಂದಿರಾನಗರ 100 ಅಡಿ ರಸ್ತೆಯ ಪಕ್ಕದ ಲೇಔಟ್‌ನಲ್ಲಿ ಎರಡು ದಿನಗಳಿಂದ ನೀರಿನ ಸಂಪರ್ಕ ಸ್ಥಗಿತಗೊಂಡಿದೆ.",
        "department": "water_supply", "category": "no_supply", "urgency": "medium", "location": "Indiranagar", "duration": "2 days"
    },

    # --- WATER SUPPLY (pipeline_leakage) ---
    {
        "text": "ಮುಖ್ಯ ರಸ್ತೆಯ ಅಡಿಯಲ್ಲಿ ಕಾವೇರಿ ನೀರಿನ ಪೈಪ್ ಒಡೆದು ರಸ್ತೆಯಲ್ಲೆಲ್ಲಾ ನದಿಯಂತೆ ನೀರು ಹರಿಯುತ್ತಿದೆ. ಸಾವಿರಾರು ಲೀಟರ್ ಶುದ್ಧ ನೀರು ವ್ಯರ್ಥವಾಗುತ್ತಿದೆ.",
        "department": "water_supply", "category": "pipeline_leakage", "urgency": "high", "location": "Vijayanagar", "duration": "2 days"
    },
    {
        "text": "ಹೆಬ್ಬಾಳ ರಿಂಗ್ ರಸ್ತೆ ಬಳಿ ನೆಲದಡಿ ಅಳವಡಿಸಿರುವ ನೀರಿನ ಪೈಪ್‌ಲೈನ್ ಒಡೆದು ರಸ್ತೆಯ ಮೇಲೆ ನೀರು ನಿಲ್ಲುತ್ತಿದೆ, ವಾಹನ ಸವಾರರಿಗೆ ಸ್ಕಿಡ್ ಆಗುವ ಅಪಾಯವಿದೆ.",
        "department": "water_supply", "category": "pipeline_leakage", "urgency": "critical", "location": "Hebbal", "duration": "1 day"
    },
    {
        "text": "ನಮ್ಮ ಮನೆಯ ಮುಂದಿನ ನೀರಿನ ಕೊಳವೆ ಒಡೆದು ಕಳೆದ ೨೪ ಗಂಟೆಯಿಂದ ನೀರು ನಿರಂತರವಾಗಿ ಸೋರಿಕೆಯಾಗುತ್ತಿದೆ, ಕೂಡಲೇ ದುರಸ್ತಿ ಮಾಡಿ.",
        "department": "water_supply", "category": "pipeline_leakage", "urgency": "medium", "location": "Basavanagudi", "duration": "24 hours"
    },
    {
        "text": "ವೈಟ್‌ಫೀಲ್ಡ್ ಮುಖ್ಯರಸ್ತೆಯ ತಿರುವಿನಲ್ಲಿ ಜಲಮಂಡಳಿ ಪೈಪ್‌ಲೈನ್ ಸೋರಿಕೆಯಾಗಿ ರಸ್ತೆ ಕುಸಿಯುವ ಹಂತ ತಲುಪಿದೆ.",
        "department": "water_supply", "category": "pipeline_leakage", "urgency": "critical", "location": "Whitefield", "duration": "3 days"
    },
    {
        "text": "ಬಿಟಿಎಂ ಲೇಔಟ್ 2ನೇ ಹಂತದಲ್ಲಿ ವಾಟರ್ ಸಪ್ಲೈ ವಾಲ್ವ್ ಲೀಕ್ ಆಗುತ್ತಿದ್ದು ನೀರಿನ ಪ್ರೆಶರ್ ಕಡಿಮೆಯಾಗಿದೆ.",
        "department": "water_supply", "category": "pipeline_leakage", "urgency": "low", "location": "BTM Layout", "duration": "4 days"
    },

    # --- WATER SUPPLY (contamination) ---
    {
        "text": "ನಮ್ಮ ನಲ್ಲಿಯಲ್ಲಿ ಕಪ್ಪು ಬಣ್ಣದ ದುರ್ವಾಸನೆ ಯುಕ್ತ ಕಲುಷಿತ ನೀರು ಬರುತ್ತಿದೆ. ಈ ನೀರನ್ನು ಕುಡಿದು ಬಡಾವಣೆಯ ಮಕ್ಕಳು ವಾಂತಿ-ಭೇದಿಯಿಂದ ಆಸ್ಪತ್ರೆಗೆ ದಾಖಲಾಗಿದ್ದಾರೆ.",
        "department": "water_supply", "category": "contamination", "urgency": "critical", "location": "Shivajinagar", "duration": "2 days"
    },
    {
        "text": "ಕಾವೇರಿ ನೀರಿನ ಜೊತೆ ಚರಂಡಿ ನೀರು ಮಿಶ್ರಣವಾಗಿ ಕೊಳಕು ನೀರು ಸರಬರಾಜಾಗುತ್ತಿದೆ. ತಕ್ಷಣ ಪೈಪ್ ತಪಾಸಣೆ ನಡೆಸಿ ಶುದ್ಧ ನೀರು ಕೊಡಿ.",
        "department": "water_supply", "category": "contamination", "urgency": "critical", "location": "Yeshwanthpur", "duration": "3 days"
    },
    {
        "text": "ಟ್ಯಾಪ್ ನೀರಿನಲ್ಲಿ ಕೆಸರು ಹಾಗೂ ಹುಳುಗಳು ಕಂಡುಬರುತ್ತಿವೆ, ನೀರು ಕುಡಿಯಲು ಯೋಗ್ಯವಾಗಿಲ್ಲ.",
        "department": "water_supply", "category": "contamination", "urgency": "high", "location": "Banashankari", "duration": "2 days"
    },
    {
        "text": "ಕಳೆದ ಎರಡು ದಿನಗಳಿಂದ ಸರಬರಾಜಾಗುತ್ತಿರುವ ನೀರು ಹಳದಿ ಬಣ್ಣದಲ್ಲಿದ್ದು ಕೆಟ್ಟ ವಾಸನೆ ಬರುತ್ತಿದೆ.",
        "department": "water_supply", "category": "contamination", "urgency": "medium", "location": "Yelahanka", "duration": "2 days"
    },

    # --- WATER SUPPLY (low_pressure) ---
    {
        "text": "ನಮ್ಮ ರಸ್ತೆಯ ಕೊನೆಯ ಮನೆಗಳಿಗೆ ನೀರಿನ ಒತ್ತಡ ಅತ್ಯಂತ ಕಡಿಮೆಯಾಗಿದೆ. ಮೋಟಾರ್ ಹಾಕಿದರೂ ಸಂಪಿಗೆ ನೀರು ತುಂಬುತ್ತಿಲ್ಲ.",
        "department": "water_supply", "category": "low_pressure", "urgency": "medium", "location": "HSR Layout", "duration": "1 week"
    },
    {
        "text": "ಕಳೆದ ಹದಿನೈದು ದಿನಗಳಿಂದ ನೀರು ಕೇವಲ ಹನಿ ಹನಿಯಾಗಿ ಬರುತ್ತಿದೆ. ಅರ್ಧ ಬಕೆಟ್ ನೀರು ತುಂಬಲು ಗಂಟೆಗಟ್ಟಲೆ ಕಾಯಬೇಕಾಗಿದೆ.",
        "department": "water_supply", "category": "low_pressure", "urgency": "medium", "location": "Jayanagar", "duration": "15 days"
    },
    {
        "text": "ವಾಟರ್ ಪ್ರೆಶರ್ ತೀರಾ ಕಡಿಮೆಯಿರುವುದರಿಂದ ಮೊದಲ ಮಹಡಿಗೆ ನೀರು ಏರುತ್ತಿಲ್ಲ, ಕವಾಟ ಸರಿಪಡಿಸಿ.",
        "department": "water_supply", "category": "low_pressure", "urgency": "low", "location": "Malleshwaram", "duration": "5 days"
    },

    # --- ELECTRICITY (power_outage) ---
    {
        "text": "ರಾಜಾಜಿನಗರ 2ನೇ ಬ್ಲಾಕ್‌ನಲ್ಲಿ ಬೆಳಗ್ಗೆಯಿಂದ ವಿದ್ಯುತ್ ಸಂಪರ್ಕ ಕಡಿತಗೊಂಡಿದೆ. ಆಸ್ಪತ್ರೆ ಮತ್ತು ಮನೆಗಳಲ್ಲಿ ಇನ್ವರ್ಟರ್ ಬ್ಯಾಟರಿ ಕೂಡ ಖಾಲಿಯಾಗಿದೆ.",
        "department": "electricity", "category": "power_outage", "urgency": "critical", "location": "Rajajinagar", "duration": "10 hours"
    },
    {
        "text": "ಕಳೆದ ೬ ಗಂಟೆಯಿಂದ ನಿರಂತರ ಕರೆಂಟ್ ಇಲ್ಲ. ಬೆಸ್ಕಾಂ ಸಹಾಯವಾಣಿಗೆ ಕರೆ ಮಾಡಿದರೂ ಯಾರೂ ಉತ್ತರಿಸುತ್ತಿಲ್ಲ.",
        "department": "electricity", "category": "power_outage", "urgency": "high", "location": "Indiranagar", "duration": "6 hours"
    },
    {
        "text": "ದಿನಕ್ಕೆ ನಾಲ್ಕೈದು ಬಾರಿ ಪದೇ ಪದೇ ವಿದ್ಯುತ್ ಕಡಿತವಾಗುತ್ತಿದ್ದು, ಎಲೆಕ್ಟ್ರಾನಿಕ್ ಉಪಕರಣಗಳು ಹಾಳಾಗುತ್ತಿವೆ.",
        "department": "electricity", "category": "power_outage", "urgency": "medium", "location": "Whitefield", "duration": "3 days"
    },
    {
        "text": "ಮಳೆ ಗಾಳಿಯಿಂದಾಗಿ ವಿದ್ಯುತ್ ಮಾರ್ಗ ತುಂಡಾಗಿದ್ದು ಇಡೀ ಬಡಾವಣೆ ಕತ್ತಲೆಯಲ್ಲಿದೆ.",
        "department": "electricity", "category": "power_outage", "urgency": "high", "location": "Hebbal", "duration": "8 hours"
    },
    {
        "text": "ಮಧ್ಯಾಹ್ನದಿಂದ ವಿದ್ಯುತ್ ಕೈಕೊಟ್ಟಿದೆ, ದಯವಿಟ್ಟು ಲೈನ್ ಮ್ಯಾನ್ ಕಳಿಸಿ ಪರಿಶೀಲಿಸಿ.",
        "department": "electricity", "category": "power_outage", "urgency": "low", "location": "Koramangala", "duration": "3 hours"
    },

    # --- ELECTRICITY (transformer_issue) ---
    {
        "text": "ನಮ್ಮ ಬೀದಿಯ ಟ್ರಾನ್ಸ್‌ಫಾರ್ಮರ್‌ನಲ್ಲಿ ಬೆಂಕಿ ಕಿಡಿಗಳು ಹಾರುತ್ತಿದ್ದು ಭಾರೀ ಸದ್ದು ಬರುತ್ತಿದೆ. ಪಕ್ಕದಲ್ಲೇ ಶಾಲೆ ಇದ್ದು ಮಕ್ಕಳಿಗೆ ಜೀವಭಯವಿದೆ, ಕೂಡಲೇ ವಿದ್ಯುತ್ ನಿಲ್ಲಿಸಿ ಸರಿಪಡಿಸಿ!",
        "department": "electricity", "category": "transformer_issue", "urgency": "critical", "location": "Basavanagudi", "duration": "1 hour"
    },
    {
        "text": "ಟ್ರಾನ್ಸ್‌ಫಾರ್ಮರ್ ಸ್ಫೋಟಗೊಂಡು ಹೊಗೆ ಬರುತ್ತಿದೆ ಮತ್ತು ರಸ್ತೆಗೆ ಆಯಿಲ್ ಸೋರಿಕೆಯಾಗುತ್ತಿದೆ.",
        "department": "electricity", "category": "transformer_issue", "urgency": "critical", "location": "Vijayanagar", "duration": "30 mins"
    },
    {
        "text": "ಲೋಕಲ್ ಟ್ರಾನ್ಸ್‌ಫಾರ್ಮರ್ ಸುಟ್ಟುಹೋಗಿದ್ದು ಇಡೀ ರಸ್ತೆಗೆ ಲೋ ವೋಲ್ಟೇಜ್ ಸಮಸ್ಯೆ ಉಂಟಾಗಿದೆ.",
        "department": "electricity", "category": "transformer_issue", "urgency": "high", "location": "Yelahanka", "duration": "12 hours"
    },
    {
        "text": "ಟ್ರಾನ್ಸ್‌ಫಾರ್ಮರ್ ಫೆನ್ಸಿಂಗ್ ಮುರಿದಿದ್ದು ಪ್ರಾಣಿಗಳು ಒಳಗೆ ನುಗ್ಗುವ ಅಪಾಯವಿದೆ, ಸುರಕ್ಷತಾ ಬೇಲಿ ದುರಸ್ತಿ ಮಾಡಿ.",
        "department": "electricity", "category": "transformer_issue", "urgency": "medium", "location": "BTM Layout", "duration": "1 week"
    },

    # --- ELECTRICITY (meter_issue) ---
    {
        "text": "ಮನೆಯ ಎಲೆಕ್ಟ್ರಿಕ್ ಮೀಟರ್‌ನಲ್ಲಿ ಶಾರ್ಟ್ ಸರ್ಕ್ಯೂಟ್ ಆಗಿ ಸುಟ್ಟ ವಾಸನೆ ಬರುತ್ತಿದೆ, ದಯವಿಟ್ಟು ತುರ್ತಾಗಿ ಬದಲಾಯಿಸಿ.",
        "department": "electricity", "category": "meter_issue", "urgency": "high", "location": "HSR Layout", "duration": "2 hours"
    },
    {
        "text": "ವಿದ್ಯುತ್ ಮೀಟರ್ ಡಿಸ್ಪ್ಲೇ ಕೆಲಸ ಮಾಡುತ್ತಿಲ್ಲ ಮತ್ತು ಅನಗತ್ಯವಾಗಿ ಬಿಲ್ ಜಾಸ್ತಿ ಬರುತ್ತಿದೆ.",
        "department": "electricity", "category": "meter_issue", "urgency": "low", "location": "Jayanagar", "duration": "2 weeks"
    },
    {
        "text": "ಹೊಸ ಡಿಜಿಟಲ್ ಮೀಟರ್ ಅಳವಡಿಸಿದ ನಂತರ ವೇಗವಾಗಿ ತಿರುಗುತ್ತಿದೆ, ಮೀಟರ್ ಟೆಸ್ಟಿಂಗ್ ಮಾಡಿಸಿಕೊಡಿ.",
        "department": "electricity", "category": "meter_issue", "urgency": "low", "location": "Malleshwaram", "duration": "10 days"
    },

    # --- ROADS (pothole) ---
    {
        "text": "ಮುಖ್ಯ ರಸ್ತೆಯಲ್ಲಿ ಆಳವಾದ ದೊಡ್ಡ ಗುಂಡಿ ಬಿದ್ದಿದ್ದು ನಿನ್ನೆ ರಾತ್ರಿ ಬೈಕ್ ಸವಾರ ಬಿದ್ದು ಗಂಭೀರವಾಗಿ ಗಾಯಗೊಂಡಿದ್ದಾರೆ. ತಕ್ಷಣ ಡಾಂಬರೀಕರಣ ಮಾಡಿ ಗುಂಡಿ ಮುಚ್ಚಿ.",
        "department": "roads", "category": "pothole", "urgency": "critical", "location": "Indiranagar", "duration": "2 weeks"
    },
    {
        "text": "ಬಸ್ ನಿಲ್ದಾಣದ ಎದುರು ದೊಡ್ಡ ಹೊಂಡ ಬಿದ್ದಿದ್ದು ಮಳೆ ನೀರು ತುಂಬಿ ಕೆರೆಯಂತಾಗಿದೆ, ವಾಹನಗಳು ಗುಂಡಿಗೆ ಸಿಲುಕುತ್ತಿವೆ.",
        "department": "roads", "category": "pothole", "urgency": "high", "location": "Yeshwanthpur", "duration": "5 days"
    },
    {
        "text": "ರಸ್ತೆಯುದ್ದಕ್ಕೂ ಸಾಲು ಸಾಲು ಗುಂಡಿಗಳು ಬಿದ್ದಿದ್ದು ವಾಹನ ಚಾಲನೆ ಅಸಾಧ್ಯವಾಗಿದೆ.",
        "department": "roads", "category": "pothole", "urgency": "medium", "location": "Koramangala", "duration": "1 month"
    },
    {
        "text": "ಕ್ರಾಸ್ ರಸ್ತೆಯಲ್ಲಿ ಸಣ್ಣ ಗುಂಡಿ ಬಿದ್ದಿದ್ದು ದಿನದಿಂದ ದಿನಕ್ಕೆ ದೊಡ್ಡದಾಗುತ್ತಿದೆ, ಡಾಂಬರು ಹಾಕಿ ಮುಚ್ಚಿ.",
        "department": "roads", "category": "pothole", "urgency": "low", "location": "Rajajinagar", "duration": "10 days"
    },

    # --- ROADS (damaged_road) ---
    {
        "text": "ಪೈಪ್‌ಲೈನ್ ಕಾಮಗಾರಿ ಮುಗಿದ ನಂತರ ರಸ್ತೆಯನ್ನು ಅಗೆದು ಹಾಗೆಯೇ ಬಿಟ್ಟಿದ್ದಾರೆ. ಕಲ್ಲು ಮಣ್ಣು ಎದ್ದು ರಸ್ತೆ ಸಂಪೂರ್ಣ ಹಾಳಾಗಿದೆ.",
        "department": "roads", "category": "damaged_road", "urgency": "medium", "location": "Whitefield", "duration": "3 weeks"
    },
    {
        "text": "ಇಡೀ ಬಡಾವಣೆಯ ಮುಖ್ಯ ರಸ್ತೆಯ ಡಾಂಬರು ಕಿತ್ತುಹೋಗಿದ್ದು ಬರೀ ಜಲ್ಲಿಕಲ್ಲುಗಳು ಚಲ್ಲಿವೆ, ಪಾದಚಾರಿಗಳು ನಡೆಯಲು ಕಷ್ಟವಾಗಿದೆ.",
        "department": "roads", "category": "damaged_road", "urgency": "medium", "location": "Hebbal", "duration": "2 months"
    },
    {
        "text": "ರಸ್ತೆಯ ಬದಿ ಕುಸಿದು ವಾಹನಗಳು ಚರಂಡಿಗೆ ಬೀಳುವ ಅಪಾಯವಿದೆ, ತಡೆಗೋಡೆ ನಿರ್ಮಿಸಿ ರಸ್ತೆ ಸರಿಪಡಿಸಿ.",
        "department": "roads", "category": "damaged_road", "urgency": "high", "location": "Banashankari", "duration": "4 days"
    },

    # --- ROADS (road_blockage) ---
    {
        "text": "ನಿನ್ನೆ ರಾತ್ರಿಯ ಬಿರುಗಾಳಿಗೆ ಬೃಹತ್ ಮರ ಬುಡಸಮೇತ ರಸ್ತೆಗೆ ಬಿದ್ದು ಸಂಚಾರ ಸಂಪೂರ್ಣ ಬಂದ್ ಆಗಿದೆ. ಆಂಬುಲೆನ್ಸ್ ಕೂಡ ಹೋಗಲು ಜಾಗವಿಲ್ಲ, ತಕ್ಷಣ ತೆರವುಗೊಳಿಸಿ.",
        "department": "roads", "category": "road_blockage", "urgency": "critical", "location": "Basavanagudi", "duration": "12 hours"
    },
    {
        "text": "ಕಟ್ಟಡ ನಿರ್ಮಾಣದ ತ್ಯಾಜ್ಯ ಮತ್ತು ಜಲ್ಲಿ ಮರಳನ್ನು ರಸ್ತೆಯ ಮೇಲೆ ಅಕ್ರಮವಾಗಿ ಸುರಿದು ಸಂಚಾರಕ್ಕೆ ಅಡ್ಡಿಪಡಿಸಲಾಗಿದೆ.",
        "department": "roads", "category": "road_blockage", "urgency": "high", "location": "BTM Layout", "duration": "2 days"
    },
    {
        "text": "ರಸ್ತೆಯ ಮಧ್ಯೆ ವಿದ್ಯುತ್ ಕಂಬ ವಾಲಿ ನಿಂತಿದ್ದು ವಾಹನ ಸಂಚಾರಕ್ಕೆ ಅಡಚಣೆಯಾಗಿದೆ.",
        "department": "roads", "category": "road_blockage", "urgency": "high", "location": "Vijayanagar", "duration": "1 day"
    },

    # --- ROADS (drainage_issue) ---
    {
        "text": "ರಸ್ತೆ ಬದಿಯ ಮಳೆನೀರು ಚರಂಡಿ ಕಟ್ಟಿಕೊಂಡಿದ್ದು ಸಣ್ಣ ಮಳೆಗೂ ರಸ್ತೆಯೆಲ್ಲಾ ಜಲಾವೃತವಾಗುತ್ತಿದೆ, ನೀರು ಮನೆಗಳ ಒಳಗೆ ನುಗ್ಗುತ್ತಿದೆ.",
        "department": "roads", "category": "drainage_issue", "urgency": "critical", "location": "HSR Layout", "duration": "3 days"
    },
    {
        "text": "ಚರಂಡಿಯ ಮೇಲಿನ ಕಾಂಕ್ರೀಟ್ ಸ್ಲ್ಯಾಬ್ ಮುರಿದು ಬಿದ್ದಿದ್ದು ಪಾದಚಾರಿಗಳು ಚರಂಡಿಗೆ ಬೀಳುವ ಅಪಾಯವಿದೆ.",
        "department": "roads", "category": "drainage_issue", "urgency": "high", "location": "Jayanagar", "duration": "1 week"
    },
    {
        "text": "ರಾಜಕಾಲುವೆ ಹೂಳೆತ್ತದೆ ರಸ್ತೆ ಬದಿಯಲ್ಲಿ ಕೊಳಚೆ ನೀರು ನಿಂತು ಸೊಳ್ಳೆಗಳ ಕಾಟ ಹೆಚ್ಚಾಗಿದೆ.",
        "department": "roads", "category": "drainage_issue", "urgency": "medium", "location": "Shivajinagar", "duration": "2 weeks"
    },

    # --- SANITATION (garbage_accumulation) ---
    {
        "text": "ನಮ್ಮ ಶಾಲೆಯ ಬಳಿಯ ರಸ್ತೆ ಬದಿಯಲ್ಲಿ ಅಪಾರ ಪ್ರಮಾಣದ ಕಸದ ರಾಶಿ ಬಿದ್ದಿದ್ದು ವಿಪರೀತ ದುರ್ನಾತ ಬೀರುತ್ತಿದೆ. ಸಾಂಕ್ರಾಮಿಕ ರೋಗ ಹರಡುವ ಭೀತಿಯಿದೆ, ತಕ್ಷಣ ಕಸ ತೆರವು ಮಾಡಿ.",
        "department": "sanitation", "category": "garbage_accumulation", "urgency": "critical", "location": "Shivajinagar", "duration": "5 days"
    },
    {
        "text": "ಖಾಲಿ ನಿವೇಶನದಲ್ಲಿ ಜನರು ಅನಧಿಕೃತವಾಗಿ ತ್ಯಾಜ್ಯ ಸುರಿಯುತ್ತಿದ್ದು ಕಸದ ರಾಶಿಯಲ್ಲಿ ಬೀದಿನಾಯಿಗಳು ಹಾವಳಿ ಮಾಡುತ್ತಿವೆ.",
        "department": "sanitation", "category": "garbage_accumulation", "urgency": "high", "location": "Malleshwaram", "duration": "10 days"
    },
    {
        "text": "ತರಕಾರಿ ಮಾರುಕಟ್ಟೆಯ ಕಸವನ್ನು ರಸ್ತೆಯಲ್ಲೇ ಬಿಟ್ಟು ಹೋಗಿದ್ದು ಇಡೀ ಪ್ರದೇಶ ಗಬ್ಬು ನಾರುತ್ತಿದೆ.",
        "department": "sanitation", "category": "garbage_accumulation", "urgency": "high", "location": "Yeshwanthpur", "duration": "3 days"
    },
    {
        "text": "ಪಾರ್ಕ್ ಪಕ್ಕದಲ್ಲಿ ಪ್ಲಾಸ್ಟಿಕ್ ಹಾಗೂ ಒಣ ಕಸದ ರಾಶಿ ಬಿದ್ದಿದೆ, ಕ್ಲೀನ್ ಮಾಡಿಸಿ.",
        "department": "sanitation", "category": "garbage_accumulation", "urgency": "low", "location": "Indiranagar", "duration": "1 week"
    },

    # --- SANITATION (waste_collection_problem) ---
    {
        "text": "ನಮ್ಮ ಬಡಾವಣೆಗೆ ಕಳೆದ ಒಂದು ವಾರದಿಂದ ಬಿಬಿಎಂಪಿ ಕಸದ ಆಟೋ ಅಥವಾ ಲಾರಿ ಬಂದಿಲ್ಲ. ಮನೆಗಳಲ್ಲಿ ಕಸ ಕೊಳೆಯುತ್ತಿದೆ.",
        "department": "sanitation", "category": "waste_collection_problem", "urgency": "high", "location": "Yelahanka", "duration": "1 week"
    },
    {
        "text": "ಮನೆ ಮನೆ ಕಸ ಸಂಗ್ರಹಣೆ ನಿಯಮಿತವಾಗಿ ನಡೆಯುತ್ತಿಲ್ಲ, ವಾರಕ್ಕೆ ಒಂದು ದಿನ ಮಾತ್ರ ಕಸದ ಗಾಡಿ ಬರುತ್ತಿದೆ.",
        "department": "sanitation", "category": "waste_collection_problem", "urgency": "medium", "location": "Rajajinagar", "duration": "2 weeks"
    },
    {
        "text": "ಪೌರಕಾರ್ಮಿಕರು ಹಸಿ ಕಸ ಒಣ ಕಸ ಸರಿಯಾಗಿ ಸಂಗ್ರಹಿಸುತ್ತಿಲ್ಲ, ದಯವಿಟ್ಟು ಕ್ರಮ ಜರುಗಿಸಿ.",
        "department": "sanitation", "category": "waste_collection_problem", "urgency": "low", "location": "Basavanagudi", "duration": "5 days"
    },

    # --- SANITATION (public_toilet_issue) ---
    {
        "text": "ಬಸ್ ನಿಲ್ದಾಣದ ಬಳಿಯ ಸಾರ್ವಜನಿಕ ಶೌಚಾಲಯದಲ್ಲಿ ನೀರಿನ ಸೌಲಭ್ಯವಿಲ್ಲದೆ ಗಬ್ಬು ನಾರುತ್ತಿದೆ, ಬಾಗಿಲುಗಳು ಕೂಡ ಮುರಿದಿವೆ.",
        "department": "sanitation", "category": "public_toilet_issue", "urgency": "high", "location": "Koramangala", "duration": "2 weeks"
    },
    {
        "text": "ಸಾರ್ವಜನಿಕ ಮಹಿಳಾ ಶೌಚಾಲಯ ಸ್ವಚ್ಛತೆ ಇಲ್ಲದೆ ಬೀಗ ಹಾಕಲಾಗಿದೆ, ಪ್ರಯಾಣಿಕರಿಗೆ ತುಂಬಾ ಸಮಸ್ಯೆಯಾಗಿದೆ.",
        "department": "sanitation", "category": "public_toilet_issue", "urgency": "medium", "location": "Hebbal", "duration": "10 days"
    },
    {
        "text": "ಕಮ್ಯುನಿಟಿ ಶೌಚಾಲಯದ ನಲ್ಲಿಗಳು ಕಳುವಾಗಿದ್ದು ದುರಸ್ತಿ ಕಾರ್ಯ ಮಾಡಬೇಕಾಗಿದೆ.",
        "department": "sanitation", "category": "public_toilet_issue", "urgency": "low", "location": "Vijayanagar", "duration": "3 weeks"
    },

    # --- SANITATION (sewage_problem) ---
    {
        "text": "ಒಳಚರಂಡಿ ಮ್ಯಾನ್‌ಹೋಲ್ ಮುಚ್ಚಳ ಒಡೆದು ಮಲಮೂತ್ರದ ಕೊಳಚೆ ನೀರು ರಸ್ತೆಯ ಮೇಲೆ ಉಕ್ಕಿ ಹರಿಯುತ್ತಿದೆ. ಜನರು ಓಡಾಡಲು ಸಾಧ್ಯವಾಗುತ್ತಿಲ್ಲ, ತಕ್ಷಣ ಸಕ್ಕಿಂಗ್ ಯಂತ್ರ ಕಳಿಸಿ.",
        "department": "sanitation", "category": "sewage_problem", "urgency": "critical", "location": "BTM Layout", "duration": "1 day"
    },
    {
        "text": "ಚರಂಡಿ ನೀರು ಬ್ಯಾಕ್ ಫ್ಲೋ ಆಗಿ ಮನೆಗಳ ಬಾತ್ ರೂಮ್‌ಗಳಿಗೆ ನುಗ್ಗುತ್ತಿದೆ, ತಕ್ಷಣ ಒಳಚರಂಡಿ ಬ್ಲಾಕೇಜ್ ತೆರವು ಮಾಡಿ.",
        "department": "sanitation", "category": "sewage_problem", "urgency": "critical", "location": "Whitefield", "duration": "12 hours"
    },
    {
        "text": "ಅಂಡರ್ ಗ್ರೌಂಡ್ ಡ್ರೈನೇಜ್ ಪೈಪ್ ಬ್ಲಾಕ್ ಆಗಿ ದುರ್ನಾತ ಹರಡುತ್ತಿದೆ.",
        "department": "sanitation", "category": "sewage_problem", "urgency": "high", "location": "HSR Layout", "duration": "4 days"
    },

    # --- STREET LIGHTS (light_not_working) ---
    {
        "text": "ನಮ್ಮ ಮನೆಯ ಮುಂದಿನ 12ನೇ ಕಂಬದ ಬೀದಿ ದೀಪ ಕಳೆದ ನಾಲ್ಕು ದಿನಗಳಿಂದ ಬೆಳಗುತ್ತಿಲ್ಲ, ರಾತ್ರಿ ಕತ್ತಲೆಯಾಗುತ್ತಿದೆ.",
        "department": "street_lights", "category": "light_not_working", "urgency": "medium", "location": "Jayanagar", "duration": "4 days"
    },
    {
        "text": "ಬೀದಿ ದೀಪದ ಬಲ್ಬ್ ಫ್ಯೂಸ್ ಹೋಗಿದೆ, ಹೊಸ ಎಲ್ಇಡಿ ಬಲ್ಬ್ ಅಳವಡಿಸಿ.",
        "department": "street_lights", "category": "light_not_working", "urgency": "low", "location": "Malleshwaram", "duration": "1 week"
    },
    {
        "text": "ಮುಖ್ಯ ರಸ್ತೆಯ ತಿರುವಿನಲ್ಲಿರುವ ಸ್ಟ್ರೀಟ್ ಲೈಟ್ ಆಫ್ ಆಗಿದ್ದು ರಾತ್ರಿ ಅಪಘಾತ ಸಂಭವಿಸುತ್ತಿದೆ.",
        "department": "street_lights", "category": "light_not_working", "urgency": "high", "location": "Indiranagar", "duration": "3 days"
    },

    # --- STREET LIGHTS (multiple_lights_not_working) ---
    {
        "text": "ಇಡೀ 8ನೇ ಮುಖ್ಯ ರಸ್ತೆಯ 10ಕ್ಕೂ ಹೆಚ್ಚು ಬೀದಿ ದೀಪಗಳು ಕಳೆದ ಒಂದು ವಾರದಿಂದ ಆಫ್ ಆಗಿವೆ. ಇಡೀ ಏರಿಯಾ ಕತ್ತಲೆಯಲ್ಲಿ ಮುಳುಗಿದ್ದು ಮಹಿಳೆಯರಿಗೆ ಓಡಾಡಲು ಭಯವಾಗುತ್ತಿದೆ.",
        "department": "street_lights", "category": "multiple_lights_not_working", "urgency": "high", "location": "Rajajinagar", "duration": "1 week"
    },
    {
        "text": "ನಮ್ಮ ಲೇಔಟ್‌ನ ಎಲ್ಲ ಬೀದಿ ದೀಪಗಳು ಕೆಟ್ಟು ಹೋಗಿದ್ದು ಸರಗಳ್ಳತನದ ಭಯವಿದೆ, ದಯವಿಟ್ಟು ಲೈನ್ ಸರಿಪಡಿಸಿ.",
        "department": "street_lights", "category": "multiple_lights_not_working", "urgency": "high", "location": "Basavanagudi", "duration": "5 days"
    },
    {
        "text": "ಪಾರ್ಕ್ ಸುತ್ತಲಿನ ಎಲ್ಲಾ ಸೋಲಾರ್ ದೀಪಗಳು ಆಫ್ ಆಗಿವೆ, ವಾಕಿಂಗ್ ಹೋಗುವವರಿಗೆ ಕಷ್ಟವಾಗಿದೆ.",
        "department": "street_lights", "category": "multiple_lights_not_working", "urgency": "medium", "location": "Koramangala", "duration": "2 weeks"
    },

    # --- STREET LIGHTS (damaged_pole) ---
    {
        "text": "ವಾಹನ ಡಿಕ್ಕಿಯಾಗಿ ಬೀದಿ ದೀಪದ ಕಂಬ ರಸ್ತೆಯ ಮೇಲೆ ಅಪಾಯಕಾರಿಯಾಗಿ ವಾಲಿದೆ ಮತ್ತು ಜೀವಂತ ಕರೆಂಟ್ ವೈರ್ ಕೆಳಗೆ ತೂಗಾಡುತ್ತಿದೆ. ತಕ್ಷಣ ಕಂಬ ಬದಲಾಯಿಸಿ!",
        "department": "street_lights", "category": "damaged_pole", "urgency": "critical", "location": "Hebbal", "duration": "2 hours"
    },
    {
        "text": "ತುಕ್ಕು ಹಿಡಿದ ಕಬ್ಬಿಣದ ವಿದ್ಯುತ್ ಕಂಬ ಬುಡದಲ್ಲಿ ಮುರಿದು ಬೀಳುವ ಹಂತದಲ್ಲಿದೆ.",
        "department": "street_lights", "category": "damaged_pole", "urgency": "high", "location": "Yeshwanthpur", "duration": "1 week"
    },
    {
        "text": "ಕಂಬದ ಜಂಕ್ಷನ್ ಬಾಕ್ಸ್ ಮುಚ್ಚಳ ತೆರೆದಿದ್ದು ಮಕ್ಕಳಿಗೆ ಮುಟ್ಟುವ ಅಪಾಯವಿದೆ.",
        "department": "street_lights", "category": "damaged_pole", "urgency": "high", "location": "Whitefield", "duration": "3 days"
    },

    # --- STREET LIGHTS (poor_illumination) ---
    {
        "text": "ಬೀದಿ ದೀಪಗಳ ಬೆಳಕು ತೀರಾ ಮಂದವಾಗಿದ್ದು ರಸ್ತೆಯಲ್ಲಿ ಏನೂ ಕಾಣಿಸುತ್ತಿಲ್ಲ, ಹೈ ಪವರ್ ಎಲ್ಇಡಿ ಲೈಟ್ ಹಾಕಿ.",
        "department": "street_lights", "category": "poor_illumination", "urgency": "low", "location": "Yelahanka", "duration": "1 month"
    },
    {
        "text": "ಮರದ ಕೊಂಬೆಗಳು ದೀಪವನ್ನು ಆವರಿಸಿಕೊಂಡಿದ್ದು ರಸ್ತೆಗೆ ಸರಿಯಾಗಿ ಬೆಳಕು ಬೀಳುತ್ತಿಲ್ಲ.",
        "department": "street_lights", "category": "poor_illumination", "urgency": "low", "location": "Banashankari", "duration": "3 weeks"
    },

    # --- PUBLIC TRANSPORT (bus_delay) ---
    {
        "text": "ಮೆಜೆಸ್ಟಿಕ್‌ನಿಂದ ವೈಟ್‌ಫೀಲ್ಡ್ ಹೋಗುವ ಬಸ್ಸುಗಳು ನಿಗದಿತ ಸಮಯಕ್ಕೆ ಬರುತ್ತಿಲ್ಲ. ಪ್ರತಿದಿನ ೪೫ ನಿಮಿಷದಿಂದ ೧ ಗಂಟೆ ತಡವಾಗುತ್ತಿದ್ದು ಕಚೇರಿಗೆ ಹೋಗುವವರಿಗೆ ತೊಂದರೆಯಾಗಿದೆ.",
        "department": "public_transport", "category": "bus_delay", "urgency": "medium", "location": "Whitefield", "duration": "2 weeks"
    },
    {
        "text": "ಬೆಳಗ್ಗೆ ಪೀಕ್ ಅವರ್‌ನಲ್ಲಿ ಬಸ್ಸುಗಳು ನಿರಂತರ ವಿಳಂಬವಾಗುತ್ತಿದ್ದು ವಿದ್ಯಾರ್ಥಿಗಳು ತರಗತಿಗೆ ತಡವಾಗಿ ತಲುಪುತ್ತಿದ್ದಾರೆ.",
        "department": "public_transport", "category": "bus_delay", "urgency": "medium", "location": "Jayanagar", "duration": "1 week"
    },
    {
        "text": "ರೂಟ್ 201 ಬಸ್ಸುಗಳು ಟೈಂಟೇಬಲ್ ಪ್ರಕಾರ ಓಡುತ್ತಿಲ್ಲ, ಸಮಯ ಪಾಲನೆ ಕಟ್ಟುನಿಟ್ಟು ಮಾಡಿ.",
        "department": "public_transport", "category": "bus_delay", "urgency": "low", "location": "Indiranagar", "duration": "1 month"
    },

    # --- PUBLIC TRANSPORT (bus_availability) ---
    {
        "text": "ನಮ್ಮ ಬಡಾವಣೆಗೆ ಸಂಜೆ ೭ ಗಂಟೆಯ ನಂತರ ಯಾವುದೇ ಬಿಎಂಟಿಸಿ ಬಸ್ ಸೇವೆ ಇರುವುದಿಲ್ಲ. ಮಹಿಳೆಯರು ಮತ್ತು ಕಾರ್ಮಿಕರು ಖಾಸಗಿ ಆಟೋಗಳಿಗೆ ದುಬಾರಿ ಹಣ ತೆರಬೇಕಾಗಿದೆ, ಹೆಚ್ಚುವರಿ ಬಸ್ ಬಿಡಿ.",
        "department": "public_transport", "category": "bus_availability", "urgency": "high", "location": "Yelahanka", "duration": "1 month"
    },
    {
        "text": "ಕಾಲೇಜು ಸಮಯದಲ್ಲಿ ಬಸ್ ಕೊರತೆ ಹೆಚ್ಚಾಗಿದ್ದು, ನಮ್ಮ ಊರಿಗೆ ಬಸ್ ಟ್ರಿಪ್ ಸಂಖ್ಯೆ ಹೆಚ್ಚಿಸಿ.",
        "department": "public_transport", "category": "bus_availability", "urgency": "medium", "location": "Hebbal", "duration": "3 weeks"
    },
    {
        "text": "ರಜಾ ದಿನಗಳಲ್ಲಿ ಬಸ್ಸುಗಳು ತೀರಾ ವಿರಳವಾಗಿರುತ್ತವೆ, ಕನಿಷ್ಠ ಪ್ರತಿ ಅರ್ಧ ಗಂಟೆಗೆ ಒಂದು ಬಸ್ ವ್ಯವಸ್ಥೆ ಮಾಡಿ.",
        "department": "public_transport", "category": "bus_availability", "urgency": "low", "location": "Basavanagudi", "duration": "2 months"
    },

    # --- PUBLIC TRANSPORT (bus_stop_issue) ---
    {
        "text": "ಬಸ್ ನಿಲ್ದಾಣದ ಮೇಲ್ಛಾವಣಿ ಮುರಿದು ಬಿದ್ದಿದ್ದು ಮಳೆ ಮತ್ತು ಬಿಸಿಲಿನಲ್ಲಿ ನಿಲ್ಲಲು ಸಾಧ್ಯವಾಗುತ್ತಿಲ್ಲ, ಆಸನಗಳು ಕೂಡ ಹಾಳಾಗಿವೆ.",
        "department": "public_transport", "category": "bus_stop_issue", "urgency": "medium", "location": "Vijayanagar", "duration": "1 month"
    },
    {
        "text": "ಬಸ್ ಸ್ಟಾಪ್ ಬೋರ್ಡ್ ಕಿತ್ತುಹೋಗಿದ್ದು ಬಸ್ಸುಗಳು ಇಲ್ಲಿ ನಿಲ್ಲದೆ ಮುಂದೆ ಹೋಗುತ್ತಿವೆ.",
        "department": "public_transport", "category": "bus_stop_issue", "urgency": "medium", "location": "Malleshwaram", "duration": "2 weeks"
    },
    {
        "text": "ಬಸ್ ತಂಗುದಾಣದ ಮುಂದೆ ಗಿಡಗಂಟಿಗಳು ಬೆಳೆದು ನಿಲ್ಲಲು ಜಾಗವಿಲ್ಲ, ಸ್ವಚ್ಛಗೊಳಿಸಿ ಆಸನ ಸರಿಪಡಿಸಿ.",
        "department": "public_transport", "category": "bus_stop_issue", "urgency": "low", "location": "Rajajinagar", "duration": "3 weeks"
    },

    # --- PUBLIC TRANSPORT (overcrowding) ---
    {
        "text": "ಬೆಳಗ್ಗಿನ ಸಮಯದಲ್ಲಿ ಬಸ್‌ನಲ್ಲಿ ಅತಿಯಾದ ಜನದಟ್ಟಣೆ ಇರುವುದರಿಂದ ವಿದ್ಯಾರ್ಥಿಗಳು ಫುಟ್‌ಬೋರ್ಡ್ ಮೇಲೆ ನಿಂತು ಪ್ರಯಾಣಿಸುತ್ತಿದ್ದಾರೆ, ಇದು ಜೀವಕ್ಕೆ ಅಪಾಯಕಾರಿಯಾಗಿದೆ.",
        "department": "public_transport", "category": "overcrowding", "urgency": "critical", "location": "Shivajinagar", "duration": "2 weeks"
    },
    {
        "text": "ಹೆಚ್ಚು ಪ್ರಯಾಣಿಕರಿರುವುದರಿಂದ ವೃದ್ಧರು ಮತ್ತು ಗರ್ಭಿಣಿಯರಿಗೆ ಬಸ್ ಹತ್ತಲು ಸಾಧ್ಯವಾಗುತ್ತಿಲ್ಲ, ಪೀಕ್ ಅವರ್‌ನಲ್ಲಿ ತ್ವರಿತ ಬಸ್ ಬಿಡಿ.",
        "department": "public_transport", "category": "overcrowding", "urgency": "high", "location": "Koramangala", "duration": "3 weeks"
    },

    # --- OTHER (general_complaint) ---
    {
        "text": "ನಾಗರಿಕ ಸೇವಾ ಕೇಂದ್ರದಲ್ಲಿ ಅರ್ಜಿ ಸಲ್ಲಿಸಿ ಒಂದು ತಿಂಗಳಾದರೂ ಯಾವುದೇ ಮಾಹಿತಿ ನೀಡಿಲ್ಲ, ಅಧಿಕಾರಿಗಳು ಸರಿಯಾಗಿ ಸ್ಪಂದಿಸುತ್ತಿಲ್ಲ.",
        "department": "other", "category": "general_complaint", "urgency": "medium", "location": "BTM Layout", "duration": "1 month"
    },
    {
        "text": "ಸಾರ್ವಜನಿಕ ಉದ್ಯಾನವನದ ಆಟಿಕೆಗಳು ಮುರಿದಿದ್ದು ಮಕ್ಕಳು ಆಟವಾಡಲು ಅಸುರಕ್ಷಿತವಾಗಿದೆ.",
        "department": "other", "category": "general_complaint", "urgency": "low", "location": "HSR Layout", "duration": "2 weeks"
    },
    {
        "text": "ರಾತ್ರಿಯ ವೇಳೆ ಅನುಮತಿಯಿಲ್ಲದೆ ದೊಡ್ಡ ಧ್ವನಿವರ್ಧಕಗಳನ್ನು ಬಳಸಿ ಶಬ್ದಮಾಲಿನ್ಯ ಮಾಡುತ್ತಿದ್ದಾರೆ, ಕ್ರಮ ಕೈಗೊಳ್ಳಿ.",
        "department": "other", "category": "general_complaint", "urgency": "high", "location": "Indiranagar", "duration": "3 days"
    }
]

# Systematic linguistic templates to expand the dataset with natural grammatical variations,
# locations, durations, and honorific forms while preserving authentic Kannada grievance semantics.
EXPANSION_TEMPLATES = [
    # Water Supply
    ("ನಮ್ಮ {location} ಬಡಾವಣೆಯಲ್ಲಿ {duration}ದಿಂದ ಕುಡಿಯುವ ನೀರು ಪೂರೈಕೆ ಸ್ಥಗಿತಗೊಂಡಿದೆ, ದಯವಿಟ್ಟು ಸರಿಪಡಿಸಿ.", "water_supply", "no_supply", "high"),
    ("{location}ದ ಮುಖ್ಯ ಬೀದಿಯಲ್ಲಿ ಕಾವೇರಿ ನೀರಿನ ಪೈಪ್ ಒಡೆದು {duration}ದಿಂದ ರಸ್ತೆಯಲ್ಲೆಲ್ಲಾ ನೀರು ವ್ಯರ್ಥವಾಗುತ್ತಿದೆ.", "water_supply", "pipeline_leakage", "high"),
    ("ನಲ್ಲಿಯಲ್ಲಿ ಕೊಳಕು ಹಾಗೂ ಕಲುಷಿತ ನೀರು ಬರುತ್ತಿದೆ, {location}ದ ಜನರು ಕುಡಿಯಲು ನೀರಿಲ್ಲದೆ ತೊಂದರೆ ಪಡುತ್ತಿದ್ದಾರೆ.", "water_supply", "contamination", "critical"),
    ("{location} ಪ್ರದೇಶದಲ್ಲಿ ನೀರಿನ ಪ್ರೆಶರ್ ಅತ್ಯಂತ ಕಡಿಮೆ ಇದ್ದು ಕಳೆದ {duration}ದಿಂದ ಮನೆಗಳಿಗೆ ನೀರು ತಲುಪುತ್ತಿಲ್ಲ.", "water_supply", "low_pressure", "medium"),

    # Electricity
    ("{location}ದಲ್ಲಿ ಕಳೆದ {duration}ದಿಂದ ನಿರಂತರ ವಿದ್ಯುತ್ ಕಡಿತವಾಗಿದ್ದು, ಬೆಸ್ಕಾಂ ಅಧಿಕಾರಿಗಳು ಗಮನಹರಿಸುತ್ತಿಲ್ಲ.", "electricity", "power_outage", "high"),
    ("{location} ರಸ್ತೆಯ ಟ್ರಾನ್ಸ್‌ಫಾರ್ಮರ್‌ನಲ್ಲಿ ಕಿಡಿ ಹಾರುತ್ತಿದ್ದು ದೊಡ್ಡ ಶಬ್ದ ಬರುತ್ತಿದೆ, ತಕ್ಷಣ ವಿದ್ಯುತ್ ನಿಲ್ಲಿಸಿ.", "electricity", "transformer_issue", "critical"),
    ("ಮನೆಯ ಎಲೆಕ್ಟ್ರಿಕ್ ಮೀಟರ್ ನಿಂತುಹೋಗಿದ್ದು, {location}ದ ಬೆಸ್ಕಾಂ ಕಚೇರಿಗೆ ದೂರು ನೀಡಿದರೂ ಸ್ಪಂದಿಸಿಲ್ಲ.", "electricity", "meter_issue", "low"),

    # Roads
    ("{location} ಮುಖ್ಯ ರಸ್ತೆಯಲ್ಲಿ ದೊಡ್ಡ ಹೊಂಡ ಬಿದ್ದಿದ್ದು ಕಳೆದ {duration}ದಿಂದ ವಾಹನಗಳು ಅಪಘಾತಕ್ಕೀಡಾಗುತ್ತಿವೆ.", "roads", "pothole", "critical"),
    ("ರಸ್ತೆ ಡಾಂಬರು ಸಂಪೂರ್ಣ ಕಿತ್ತುಹೋಗಿದ್ದು {location}ದ ಪಾದಚಾರಿಗಳಿಗೆ ನಡೆಯಲು ಕಷ್ಟವಾಗಿದೆ.", "roads", "damaged_road", "medium"),
    ("ಮಳೆಗಾಲದ ಮರ ಬಿದ್ದು {location} ರಸ್ತೆ ಸಂಚಾರ ಸಂಪೂರ್ಣ ಬಂದ್ ಆಗಿದೆ, ಕೂಡಲೇ ಮರ ತೆರವುಗೊಳಿಸಿ.", "roads", "road_blockage", "critical"),
    ("ಚರಂಡಿ ಕಟ್ಟಿಕೊಂಡಿದ್ದರಿಂದ {location} ರಸ್ತೆಯ ಮೇಲೆ ಮಳೆ ನೀರು ನಿಂತು ಸಂಚಾರ ದುಸ್ತರವಾಗಿದೆ.", "roads", "drainage_issue", "high"),

    # Sanitation
    ("{location} ಶಾಲೆಯ ಬಳಿ ಅಪಾರ ಪ್ರಮಾಣದ ಕಸದ ರಾಶಿ ಬಿದ್ದಿದ್ದು ಕಳೆದ {duration}ದಿಂದ ದುರ್ನಾತ ಹೆಚ್ಚಾಗಿದೆ.", "sanitation", "garbage_accumulation", "critical"),
    ("{location} ಬಡಾವಣೆಗೆ ಕಸ ಸಂಗ್ರಹಣೆ ಆಟೋ ಕಳೆದ {duration}ದಿಂದ ಬಂದಿಲ್ಲ, ತ್ಯಾಜ್ಯ ವಿಲೇವಾರಿ ಮಾಡಿ.", "sanitation", "waste_collection_problem", "high"),
    ("{location} ಬಸ್ ನಿಲ್ದಾಣದ ಸಾರ್ವಜನಿಕ ಶೌಚಾಲಯ ನಿರ್ವಹಣೆ ಇಲ್ಲದೆ ಕೊಳಕಾಗಿದೆ.", "sanitation", "public_toilet_issue", "medium"),
    ("ಒಳಚರಂಡಿ ಮ್ಯಾನ್‌ಹೋಲ್ ಮುಚ್ಚಳ ಒಡೆದು ಕೊಳಚೆ ನೀರು {location} ರಸ್ತೆಯಲ್ಲಿ ಉಕ್ಕಿ ಹರಿಯುತ್ತಿದೆ.", "sanitation", "sewage_problem", "critical"),

    # Street Lights
    ("{location} 5ನೇ ಕ್ರಾಸ್‌ನ ಬೀದಿ ದೀಪ ಕಳೆದ {duration}ದಿಂದ ಉರಿಯುತ್ತಿಲ್ಲ, ಕತ್ತಲೆಯಾಗಿದೆ.", "street_lights", "light_not_working", "medium"),
    ("ಇಡೀ ರಸ್ತೆಯ ಹತ್ತಾರು ಬೀದಿ ದೀಪಗಳು {duration}ದಿಂದ ಕೆಟ್ಟಿದ್ದು {location}ದಲ್ಲಿ ಕಳ್ಳತನದ ಭಯ ಹೆಚ್ಚಾಗಿದೆ.", "street_lights", "multiple_lights_not_working", "high"),
    ("ವಿದ್ಯುತ್ ಕಂಬ ಮುರಿದು ಬೀಳುವ ಹಂತದಲ್ಲಿದ್ದು {location} ರಸ್ತೆಯಲ್ಲಿ ಜೀವಂತ ವೈರ್ ತೂಗಾಡುತ್ತಿದೆ.", "street_lights", "damaged_pole", "critical"),
    ("{location} ಬಡಾವಣೆಯ ಬೀದಿ ದೀಪಗಳ ಬೆಳಕು ತೀರಾ ಮಂದವಾಗಿದೆ, ಪ್ರಕಾಶಮಾನವಾದ ಲೈಟ್ ಹಾಕಿ.", "street_lights", "poor_illumination", "low"),

    # Public Transport
    ("{location} ಮಾರ್ಗದ ಬಸ್ಸುಗಳು ನಿಗದಿತ ಸಮಯಕ್ಕೆ ಬಾರದೆ ಪ್ರತಿದಿನ {duration} ತಡವಾಗುತ್ತಿವೆ.", "public_transport", "bus_delay", "medium"),
    ("ಸಂಜೆ ವೇಳೆ {location}ಗೆ ಬಸ್ ಕೊರತೆ ಹೆಚ್ಚಾಗಿದ್ದು ಹೆಚ್ಚುವರಿ ಟ್ರಿಪ್‌ಗಳನ್ನು ಆರಂಭಿಸಿ.", "public_transport", "bus_availability", "high"),
    ("{location} ಬಸ್ ತಂಗುದಾಣದ ಮೇಲ್ಛಾವಣಿ ಒಡೆದು ಮಳೆಯಲ್ಲಿ ಪ್ರಯಾಣಿಕರು ನೆನೆಯುತ್ತಿದ್ದಾರೆ.", "public_transport", "bus_stop_issue", "medium"),
    ("{location} ಬಸ್ಸುಗಳಲ್ಲಿ ಅತಿಯಾದ ಜನದಟ್ಟಣೆ ಇರುವುದರಿಂದ ಪ್ರಯಾಣಿಕರು ಬಾಗಿಲಲ್ಲಿ ನೇತಾಡುತ್ತಿದ್ದಾರೆ.", "public_transport", "overcrowding", "critical"),

    # Other
    ("ಸಾರ್ವಜನಿಕ ಪಾರ್ಕ್ ನಿರ್ವಹಣೆ ಇಲ್ಲದೆ {location}ದಲ್ಲಿ ಅನೈತಿಕ ಚಟುವಟಿಕೆಗಳು ನಡೆಯುತ್ತಿವೆ.", "other", "general_complaint", "medium"),
]

DURATIONS = ["೨ ದಿನ", "೩ ದಿನ", "೪ ದಿನ", "೫ ದಿನ", "ಒಂದು ವಾರ", "೧೦ ದಿನ", "ಎರಡು ವಾರ", "ಒಂದು ತಿಂಗಳು"]


def generate_curated_dataset() -> pd.DataFrame:
    """Combines core authored complaints with systematic linguistic templates to build

    a balanced academic dataset without artificial duplication.
    """
    random.seed(RANDOM_SEED)
    records = []

    # 1. Add all core hand-crafted complaints
    for item in AUTHORED_COMPLAINTS:
        records.append({
            "id": str(uuid.uuid4()),
            "text": item["text"].strip(),
            "department": item["department"],
            "category": item["category"],
            "urgency": item["urgency"],
            "location": item["location"],
            "duration": item["duration"],
            "language": "kn"
        })

    # 2. Add template-expanded complaints across locations and durations
    for tmpl, dept, cat, urg in EXPANSION_TEMPLATES:
        for loc in LOCATIONS[:8]:  # 8 locations per template
            dur = random.choice(DURATIONS)
            text = tmpl.format(location=loc, duration=dur)
            records.append({
                "id": str(uuid.uuid4()),
                "text": text.strip(),
                "department": dept,
                "category": cat,
                "urgency": urg,
                "location": loc,
                "duration": dur,
                "language": "kn"
            })

    # Additional targeted examples for under-represented categories
    extra_examples = [
        ("ನಮ್ಮ ಬಡಾವಣೆಯ ಟ್ರಾನ್ಸ್‌ಫಾರ್ಮರ್ ಶಾರ್ಟ್ ಸರ್ಕ್ಯೂಟ್ ಆಗಿ ಬೆಂಕಿ ಹತ್ತಿಕೊಳ್ಳುವ ಲಕ್ಷಣಗಳಿವೆ.", "electricity", "transformer_issue", "critical", "Vijayanagar", "1 hour"),
        ("ವಿದ್ಯುತ್ ಮೀಟರ್ ಸುಟ್ಟುಹೋಗಿದ್ದು ಹೊಸ ಮೀಟರ್ ತಕ್ಷಣ ಅಳವಡಿಸಿಕೊಡಿ.", "electricity", "meter_issue", "high", "Banashankari", "3 days"),
        ("ರಸ್ತೆಯ ಅಡ್ಡಲಾಗಿ ನಿರ್ಮಾಣ ಸಾಮಗ್ರಿಗಳನ್ನು ಸುರಿದು ರಸ್ತೆ ತಡೆ ಉಂಟುಮಾಡಲಾಗಿದೆ.", "roads", "road_blockage", "high", "Koramangala", "2 days"),
        ("ಸಾರ್ವಜನಿಕ ಶೌಚಾಲಯ ಕೊಳಕಾಗಿ ದುರ್ನಾತ ಬೀರುತ್ತಿದೆ, ಮಹಿಳೆಯರಿಗೆ ಬಳಸಲು ಆಗುತ್ತಿಲ್ಲ.", "sanitation", "public_toilet_issue", "high", "Malleshwaram", "10 days"),
        ("ಬೀದಿ ದೀಪದ ಕಂಬ ವಾಲಿದ್ದು ಯಾವುದೇ ಕ್ಷಣದಲ್ಲಿ ಬೀಳಬಹುದು, ತುರ್ತಾಗಿ ರಿಪೇರಿ ಮಾಡಿ.", "street_lights", "damaged_pole", "critical", "Indiranagar", "2 days"),
        ("ಮಂದ ಬೆಳಕಿನಿಂದಾಗಿ ರಸ್ತೆಯಲ್ಲಿ ನಡೆಯಲು ಕಷ್ಟವಾಗುತ್ತಿದೆ, ಪ್ರಕಾಶಮಾನವಾದ ಲೈಟ್ ಹಾಕಿ.", "street_lights", "poor_illumination", "low", "HSR Layout", "1 month"),
        ("ರಾತ್ರಿ ೯ ಗಂಟೆಯ ನಂತರ ನಮ್ಮ ಮಾರ್ಗದಲ್ಲಿ ಯಾವುದೇ ಬಸ್ ಇರುವುದಿಲ್ಲ, ಬಸ್ ಸಂಖ್ಯೆ ಹೆಚ್ಚಿಸಿ.", "public_transport", "bus_availability", "high", "Yelahanka", "3 weeks"),
        ("ಬಸ್ ನಿಲ್ದಾಣದ ಆಸನಗಳು ಒಡೆದು ಹೋಗಿದ್ದು ವೃದ್ಧರು ನಿಲ್ಲಲು ಕಷ್ಟಪಡುತ್ತಿದ್ದಾರೆ.", "public_transport", "bus_stop_issue", "low", "Hebbal", "1 month"),
        ("ಬಸ್‌ನಲ್ಲಿ ಅತಿಯಾದ ನೂಕುನುಗ್ಗಲು ಇದ್ದು ಪ್ರಯಾಣಿಕರು ಉಸಿರುಗಟ್ಟುವ ಸ್ಥಿತಿಯಿದೆ.", "public_transport", "overcrowding", "high", "Jayanagar", "2 weeks"),
        ("ಕಚೇರಿಯಲ್ಲಿ ಅಧಿಕಾರಿಗಳು ಲಂಚ ಕೇಳುತ್ತಿದ್ದು ಸಾರ್ವಜನಿಕರಿಗೆ ತೊಂದರೆ ನೀಡುತ್ತಿದ್ದಾರೆ.", "other", "general_complaint", "high", "Rajajinagar", "1 month"),
        ("ರಸ್ತೆ ಬದಿಯಲ್ಲಿ ಪಟಾಕಿ ಸಿಡಿಸಿ ವೃದ್ಧರಿಗೆ ಮತ್ತು ರೋಗಿಗಳಿಗೆ ತೊಂದರೆ ನೀಡಲಾಗುತ್ತಿದೆ.", "other", "general_complaint", "medium", "Basavanagudi", "2 days"),
    ]

    for text, dept, cat, urg, loc, dur in extra_examples:
        records.append({
            "id": str(uuid.uuid4()),
            "text": text.strip(),
            "department": dept,
            "category": cat,
            "urgency": urg,
            "location": loc,
            "duration": dur,
            "language": "kn"
        })

    df = pd.DataFrame(records)
    # Deduplicate by text if any collision occurs
    df = df.drop_duplicates(subset=["text"]).reset_index(drop=True)
    return df


# Dedicated evaluation pairs for Phase 8 duplicate detection evaluation
LABELED_DUPLICATE_PAIRS = [
    # True Duplicates (Paraphrases / same issue in same area)
    {
        "pair_id": "dup_01",
        "text_a": "ನಮ್ಮ ಜಯನಗರ 4ನೇ ಬ್ಲಾಕ್‌ನಲ್ಲಿ ಕಳೆದ ಮೂರು ದಿನಗಳಿಂದ ಕುಡಿಯುವ ನೀರು ಬರುತ್ತಿಲ್ಲ.",
        "text_b": "ಜಯನಗರ ನಾಲ್ಕನೇ ಬ್ಲಾಕ್ ನಿವಾಸಿಗಳಿಗೆ ಮೂರು ದಿನಗಳಿಂದ ಕಾವೇರಿ ನೀರು ಸರಬರಾಜು ಆಗುತ್ತಿಲ್ಲ.",
        "is_duplicate": True,
        "relationship_type": "paraphrase_same_issue",
        "department": "water_supply",
        "category": "no_supply"
    },
    {
        "pair_id": "dup_02",
        "text_a": "ಬೀದಿ ದೀಪಗಳು ಒಂದು ವಾರದಿಂದ ಕೆಲಸ ಮಾಡುತ್ತಿಲ್ಲ.",
        "text_b": "ಕಳೆದ ಏಳು ದಿನಗಳಿಂದ ಸ್ಟ್ರೀಟ್ ಲೈಟ್ಗಳು ಬೆಳಗುತ್ತಿಲ್ಲ.",
        "is_duplicate": True,
        "relationship_type": "paraphrase_same_issue",
        "department": "street_lights",
        "category": "light_not_working"
    },
    {
        "pair_id": "dup_03",
        "text_a": "ಮುಖ್ಯ ರಸ್ತೆಯಲ್ಲಿ ಆಳವಾದ ದೊಡ್ಡ ಗುಂಡಿ ಬಿದ್ದಿದ್ದು ವಾಹನ ಸವಾರರು ಬೀಳುತ್ತಿದ್ದಾರೆ.",
        "text_b": "ಮೇನ್ ರೋಡ್‌ನಲ್ಲಿ ದೊಡ್ಡ ಪಾಟ್‌ಹೋಲ್ ಇದ್ದು ಅಪಘಾತಗಳು ಸಂಭವಿಸುತ್ತಿವೆ.",
        "is_duplicate": True,
        "relationship_type": "paraphrase_same_issue",
        "department": "roads",
        "category": "pothole"
    },
    {
        "pair_id": "dup_04",
        "text_a": "ಕಳೆದ ಐದು ದಿನಗಳಿಂದ ಕಸದ ಗಾಡಿ ಬಂದಿಲ್ಲ, ರಸ್ತೆಯಲ್ಲಿ ಕಸ ಕೊಳೆಯುತ್ತಿದೆ.",
        "text_b": "ಬಡಾವಣೆಯಲ್ಲಿ ತ್ಯಾಜ್ಯ ಸಂಗ್ರಹಣೆ ಆಟೋ ಐದು ದಿನಗಳಿಂದ ಬಂದಿಲ್ಲ, ಕಸದ ರಾಶಿ ಬಿದ್ದಿದೆ.",
        "is_duplicate": True,
        "relationship_type": "paraphrase_same_issue",
        "department": "sanitation",
        "category": "waste_collection_problem"
    },
    {
        "pair_id": "dup_05",
        "text_a": "ಟ್ರಾನ್ಸ್‌ಫಾರ್ಮರ್‌ನಲ್ಲಿ ಬೆಂಕಿ ಕಿಡಿಗಳು ಹಾರುತ್ತಿದ್ದು ಭಾರೀ ಸದ್ದು ಬರುತ್ತಿದೆ.",
        "text_b": "ವಿದ್ಯುತ್ ಟ್ರಾನ್ಸ್‌ಫಾರ್ಮರ್ ಸ್ಪಾರ್ಕ್ ಆಗುತ್ತಿದ್ದು ಜೋರಾಗಿ ಶಬ್ದ ಮಾಡುತ್ತಿದೆ.",
        "is_duplicate": True,
        "relationship_type": "paraphrase_same_issue",
        "department": "electricity",
        "category": "transformer_issue"
    },
    {
        "pair_id": "dup_06",
        "text_a": "ಮ್ಯಾನ್‌ಹೋಲ್ ಮುಚ್ಚಳ ಒಡೆದು ಕೊಳಚೆ ನೀರು ರಸ್ತೆಯಲ್ಲಿ ಹರಿಯುತ್ತಿದೆ.",
        "text_b": "ಒಳಚರಂಡಿ ನೀರು ಉಕ್ಕಿ ರಸ್ತೆಯಲ್ಲೆಲ್ಲಾ ಹರಿದು ದುರ್ನಾತ ಬರುತ್ತಿದೆ.",
        "is_duplicate": True,
        "relationship_type": "paraphrase_same_issue",
        "department": "sanitation",
        "category": "sewage_problem"
    },
    {
        "pair_id": "dup_07",
        "text_a": "ನಲ್ಲಿಯಲ್ಲಿ ಕೊಳಕು ಹಾಗೂ ಕೆಸರು ನೀರು ಬರುತ್ತಿದೆ, ಕುಡಿಯಲು ಸಾಧ್ಯವಿಲ್ಲ.",
        "text_b": "ಕಾವೇರಿ ನೀರು ಕಲುಷಿತವಾಗಿದ್ದು ವಾಸನೆ ಮತ್ತು ಕೆಸರು ಬರುತ್ತಿದೆ.",
        "is_duplicate": True,
        "relationship_type": "paraphrase_same_issue",
        "department": "water_supply",
        "category": "contamination"
    },
    {
        "pair_id": "dup_08",
        "text_a": "ವೈಟ್‌ಫೀಲ್ಡ್ ಬಸ್ಸುಗಳು ನಿಗದಿತ ಸಮಯಕ್ಕೆ ಬರುತ್ತಿಲ್ಲ, ಅರ್ಧ ಗಂಟೆ ತಡವಾಗುತ್ತಿವೆ.",
        "text_b": "ವೈಟ್‌ಫೀಲ್ಡ್ ಕಡೆಗೆ ಹೋಗುವ ಬಿಎಂಟಿಸಿ ಬಸ್ಸುಗಳು ತುಂಬಾ ವಿಳಂಬವಾಗಿ ಸಂಚರಿಸುತ್ತಿವೆ.",
        "is_duplicate": True,
        "relationship_type": "paraphrase_same_issue",
        "department": "public_transport",
        "category": "bus_delay"
    },

    # Non-Duplicates (Lexical overlap in location/civic terms but different issues or departments)
    {
        "pair_id": "non_dup_01",
        "text_a": "ಜಯನಗರ 4ನೇ ಬ್ಲಾಕ್‌ನಲ್ಲಿ ಕುಡಿಯುವ ನೀರು ಬರುತ್ತಿಲ್ಲ.",
        "text_b": "ಜಯನಗರ 4ನೇ ಬ್ಲಾಕ್‌ನಲ್ಲಿ ಬೀದಿ ದೀಪಗಳು ಕೆಟ್ಟು ಹೋಗಿವೆ.",
        "is_duplicate": False,
        "relationship_type": "same_location_different_department",
        "department": "water_supply_vs_street_lights",
        "category": "different"
    },
    {
        "pair_id": "non_dup_02",
        "text_a": "ಮುಖ್ಯ ರಸ್ತೆಯಲ್ಲಿ ಆಳವಾದ ಗುಂಡಿಗಳು ಬಿದ್ದಿವೆ.",
        "text_b": "ಮುಖ್ಯ ರಸ್ತೆಯ ಬದಿಯಲ್ಲಿ ಕಸದ ರಾಶಿ ಬಿದ್ದಿದೆ.",
        "is_duplicate": False,
        "relationship_type": "same_street_different_civic_issue",
        "department": "roads_vs_sanitation",
        "category": "different"
    },
    {
        "pair_id": "non_dup_03",
        "text_a": "ವಿದ್ಯುತ್ ಕಡಿತದಿಂದ ಮನೆಗಳಲ್ಲಿ ಕತ್ತಲೆಯಾಗಿದೆ.",
        "text_b": "ಬೀದಿ ದೀಪಗಳು ಉರಿಯದೆ ರಸ್ತೆಯಲ್ಲಿ ಕತ್ತಲೆಯಾಗಿದೆ.",
        "is_duplicate": False,
        "relationship_type": "shared_word_different_department",
        "department": "electricity_vs_street_lights",
        "category": "different"
    },
    {
        "pair_id": "non_dup_04",
        "text_a": "ಕಾವೇರಿ ನೀರಿನ ಪೈಪ್ ಒಡೆದು ರಸ್ತೆಯಲ್ಲಿ ನೀರು ಹರಿಯುತ್ತಿದೆ.",
        "text_b": "ಮಳೆನೀರು ಚರಂಡಿ ಕಟ್ಟಿಕೊಂಡಿದ್ದರಿಂದ ರಸ್ತೆಯಲ್ಲಿ ನೀರು ನಿಂತಿದೆ.",
        "is_duplicate": False,
        "relationship_type": "water_leak_vs_rain_drainage",
        "department": "water_supply_vs_roads",
        "category": "different"
    },
    {
        "pair_id": "non_dup_05",
        "text_a": "ಬಸ್ ನಿಲ್ದಾಣದ ಬಳಿ ಕಸದ ತೊಟ್ಟಿ ತುಂಬಿ ತುಳುಕುತ್ತಿದೆ.",
        "text_b": "ಬಸ್ ನಿಲ್ದಾಣದ ಮೇಲ್ಛಾವಣಿ ಮುರಿದು ಬಿದ್ದಿದೆ.",
        "is_duplicate": False,
        "relationship_type": "same_bus_stop_sanitation_vs_infrastructure",
        "department": "sanitation_vs_public_transport",
        "category": "different"
    },
    {
        "pair_id": "non_dup_06",
        "text_a": "ಟ್ರಾನ್ಸ್‌ಫಾರ್ಮರ್ ಶಾರ್ಟ್ ಸರ್ಕ್ಯೂಟ್ ಆಗಿ ಬೆಂಕಿ ಕಿಡಿಗಳು ಬರುತ್ತಿವೆ.",
        "text_b": "ಮನೆಯ ಎಲೆಕ್ಟ್ರಿಕ್ ಮೀಟರ್ ಡಿಸ್ಪ್ಲೇ ಕೆಲಸ ಮಾಡುತ್ತಿಲ್ಲ.",
        "is_duplicate": False,
        "relationship_type": "same_department_different_category_and_severity",
        "department": "electricity",
        "category": "transformer_vs_meter"
    },
    {
        "pair_id": "non_dup_07",
        "text_a": "ರಸ್ತೆಯ ಮೇಲೆ ಮರ ಬಿದ್ದು ಸಂಚಾರ ಬಂದ್ ಆಗಿದೆ.",
        "text_b": "ರಸ್ತೆಯಲ್ಲಿ ಗುಂಡಿ ಬಿದ್ದಿದ್ದು ಬೈಕ್ ಸವಾರರು ಬೀಳುತ್ತಿದ್ದಾರೆ.",
        "is_duplicate": False,
        "relationship_type": "same_department_blockage_vs_pothole",
        "department": "roads",
        "category": "blockage_vs_pothole"
    },
    {
        "pair_id": "non_dup_08",
        "text_a": "ನಲ್ಲಿಯಲ್ಲಿ ನೀರು ಹನಿ ಹನಿಯಾಗಿ ಬರುತ್ತಿದೆ, ಪ್ರೆಶರ್ ಇಲ್ಲ.",
        "text_b": "ಕೊಳವೆ ಒಡೆದು ಅಪಾರ ಪ್ರಮಾಣದ ನೀರು ರಸ್ತೆಯಲ್ಲಿ ಸೋರಿಕೆಯಾಗುತ್ತಿದೆ.",
        "is_duplicate": False,
        "relationship_type": "low_pressure_vs_pipe_burst",
        "department": "water_supply",
        "category": "low_pressure_vs_leakage"
    }
]


def split_and_save_datasets(df: pd.DataFrame, base_dir: str):
    """Splits dataset into stratified train (70%), validation (15%), test (15%) splits

    and saves both JSON and CSV representations.
    """
    raw_dir = os.path.join(base_dir, "data", "raw")
    processed_dir = os.path.join(base_dir, "data", "processed")
    train_dir = os.path.join(base_dir, "data", "train")
    val_dir = os.path.join(base_dir, "data", "validation")
    test_dir = os.path.join(base_dir, "data", "test")

    for d in [raw_dir, processed_dir, train_dir, val_dir, test_dir]:
        os.makedirs(d, exist_ok=True)

    # 1. Save raw
    df.to_json(os.path.join(raw_dir, "kannada_grievances_raw.json"), orient="records", force_ascii=False, indent=2)
    df.to_csv(os.path.join(raw_dir, "kannada_grievances_raw.csv"), index=False, encoding="utf-8")

    # 2. Save processed (cleaned)
    df.to_json(os.path.join(processed_dir, "kannada_grievances_clean.json"), orient="records", force_ascii=False, indent=2)
    df.to_csv(os.path.join(processed_dir, "kannada_grievances_clean.csv"), index=False, encoding="utf-8")

    # 3. Stratified split: 70% train, 30% temp (which splits to 15% val, 15% test)
    # Stratify primarily by department
    train_df, temp_df = train_test_split(
        df,
        test_size=0.30,
        random_state=RANDOM_SEED,
        stratify=df["department"]
    )

    val_df, test_df = train_test_split(
        temp_df,
        test_size=0.50,
        random_state=RANDOM_SEED,
        stratify=temp_df["department"]
    )

    # 4. Save splits
    train_df.to_json(os.path.join(train_dir, "train.json"), orient="records", force_ascii=False, indent=2)
    train_df.to_csv(os.path.join(train_dir, "train.csv"), index=False, encoding="utf-8")

    val_df.to_json(os.path.join(val_dir, "validation.json"), orient="records", force_ascii=False, indent=2)
    val_df.to_csv(os.path.join(val_dir, "validation.csv"), index=False, encoding="utf-8")

    test_df.to_json(os.path.join(test_dir, "test.json"), orient="records", force_ascii=False, indent=2)
    test_df.to_csv(os.path.join(test_dir, "test.csv"), index=False, encoding="utf-8")

    # 5. Save duplicate evaluation pairs
    dup_pairs_path = os.path.join(base_dir, "data", "duplicate_pairs_eval.json")
    with open(dup_pairs_path, "w", encoding="utf-8") as f:
        json.dump(LABELED_DUPLICATE_PAIRS, f, ensure_ascii=False, indent=2)

    dup_df = pd.DataFrame(LABELED_DUPLICATE_PAIRS)
    dup_df.to_csv(os.path.join(base_dir, "data", "duplicate_pairs_eval.csv"), index=False, encoding="utf-8")

    print(f"Dataset generated successfully:")
    print(f"  Total records: {len(df)}")
    print(f"  Train records: {len(train_df)} ({len(train_df)/len(df)*100:.1f}%)")
    print(f"  Validation records: {len(val_df)} ({len(val_df)/len(df)*100:.1f}%)")
    print(f"  Test records: {len(test_df)} ({len(test_df)/len(df)*100:.1f}%)")
    print(f"  Duplicate eval pairs: {len(LABELED_DUPLICATE_PAIRS)}")


if __name__ == "__main__":
    current_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
    df = generate_curated_dataset()
    split_and_save_datasets(df, current_dir)
