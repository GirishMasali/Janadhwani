# JANADHWANI: Location Analytics & Recurring Civic Hotspots

## 1. Overview
The **Location Analytics and Recurring Hotspot Subsystem** provides spatial intelligence for public grievances across the Bengaluru municipal jurisdiction (Bruhat Bengaluru Mahanagara Palike - BBMP) and Karnataka urban local bodies.

Operating directly on authentic **Kannada text and spatial metadata**, the subsystem:
1. **Extracts Localities & Wards**: Employs a built-in gazetteer and rule-based entity extractor capable of recognizing inflected Kannada place names (`ಬೆಳ್ಳಂದೂರಿನಲ್ಲಿ`, `ಎಚ್‌ಎಸ್‌ಆರ್ ಲೇಔಟ್‌ನಲ್ಲಿ`, `ಮಾರತ್‌ಹಳ್ಳಿಯಲ್ಲಿ`), ward numbers, and raw GPS coordinates.
2. **Computes Hotspot Severity Indices**: Quantifies neighborhood distress based on volume, urgency tier, and chronic repetition.
3. **Identifies Chronic Recurring Failure Areas**: Automatically flags recurring infrastructure failures (e.g., repeated pipeline bursts or chronic pothole stretches) that persist across weeks.
4. **Exports GeoJSON & Spatial Coordinates**: Supplies standard GeoJSON `FeatureCollection` for interactive GIS mapping and municipal command center visualization.

---

## 2. Location Entity Extraction Architecture

### 2.1 Kannada Morphological Inflection Handling
Kannada is an agglutinative language where case markers (*vibhakti pratyayas*) attach directly to place names without spaces:
- Locative: `ಬೆಳ್ಳಂದೂರು` + `ನಲ್ಲಿ` $\rightarrow$ `ಬೆಳ್ಳಂದೂರಿನಲ್ಲಿ`
- Genitive: `ವರ್ತೂರು` + `ದ` $\rightarrow$ `ವರ್ತೂರಿನ` / `ವರ್ತೂರ`
- Dative: `ದೊಮ್ಮಲೂರು` + `ಗೆ` $\rightarrow$ `ದೊಮ್ಮಲೂರಿಗೆ`
- Directional/Proximity: `ಕೆರೆ` + `ಬಳಿ` $\rightarrow$ `ಕೆರೆ ಬಳಿ`

Standard regex word boundaries (`\b`) fail on non-ASCII Kannada terms when suffixes follow. The extractor implements Unicode-aware negative lookahead:
```python
pattern = re.compile(
    escaped_alias + r"(?:[್ಾ-ೌ]*)(?:ನಲ್ಲಿ|ಯಲ್ಲಿ|ಯಿಂದ|ಗೆ|ಕ್ಕೆ|ದ|ರ|ರಲ್ಲಿ|ಯನ್ನು|ಹತ್ತಿರ|ಬಳಿ)?(?![ಀ-೿])",
    re.IGNORECASE
)
```
Where `(?![ಀ-೿])` ensures no subsequent Kannada characters exist, guaranteeing clean stem boundaries.

### 2.2 Bengaluru BBMP Gazetteer Centroids

| Area (EN) | Area (KN) | Ward Number | Latitude | Longitude |
| :--- | :--- | :--- | :--- | :--- |
| **Bellandur** | ಬೆಳ್ಳಂದೂರು | Ward 150 | `12.9257` | `77.6766` |
| **HSR Layout** | ಎಚ್‌ಎಸ್‌ಆರ್ ಲೇಔಟ್ | Ward 174 | `12.9121` | `77.6446` |
| **Varthur** | ವರ್ತೂರು | Ward 149 | `12.9389` | `77.7410` |
| **Domlur** | ದೊಮ್ಮಲೂರು | Ward 112 | `12.9609` | `77.6387` |
| **Doddanekkundi** | ದೊಡ್ಡನೆಕ್ಕುಂದಿ | Ward 85 | `12.9719` | `77.6968` |
| **J.P. Nagar** | ಜೆ.ಪಿ. ನಗರ | Ward 177 | `12.9063` | `77.5857` |
| **Hemmigepura** | ಹೆಮ್ಮಿಗೆಪುರ | Ward 198 | `12.8794` | `77.5186` |
| **Marathahalli** | ಮಾರತ್‌ಹಳ್ಳಿ | Ward 85 | `12.9591` | `77.6974` |
| **Whitefield** | ವೈಟ್‌ಫೀಲ್ಡ್ | Ward 84 | `12.9698` | `77.7500` |
| **Koramangala** | ಕೋರಮಂಗಲ | Ward 151 | `12.9352` | `77.6245` |

---

## 3. Hotspot Severity Index Formulation

To prevent municipal officers from being overwhelmed by raw complaint counts, the engine ranks wards using a composite **Hotspot Severity Index ($S$)**:

$$S = (N_{\text{total}} \times 1.0) + (N_{\text{critical}} \times 3.0) + (N_{\text{high}} \times 1.5)$$

### 3.1 Chronic Failure Criteria
A ward is formally designated as a **Chronic Infrastructure Hotspot** (`is_chronic = True`) when either:
$$N_{\text{total}} \ge 4 \quad \text{OR} \quad N_{\text{critical}} \ge 2$$

Chronic hotspots trigger automated supervisor escalation in the administrative dashboard.

---

## 4. API Endpoints

The location analytics engine is exposed via `/api/locations/*`:
- `GET /api/locations/hotspots`: Returns ranked ward hotspots, severity scores, and chronic flags.
- `GET /api/locations/geojson`: Returns Point geometry `FeatureCollection` for interactive map layers.
- `GET /api/locations/wards`: Returns static reference gazetteer.
- `POST /api/locations/extract`: Extracts municipal ward and coordinates from arbitrary Kannada grievance text.

---

## 5. Automated Verification & Testing

### 5.1 Backend Tests (`backend/tests/test_location_analytics.py`)
1. `test_kannada_location_extraction_gazetteer`: PASS
2. `test_ward_hotspots_aggregation_and_severity`: PASS
3. `test_geojson_feature_collection`: PASS
4. `test_api_locations_endpoints`: PASS
5. `test_complaint_auto_location_extraction_lifecycle`: PASS

### 5.2 Frontend Tests (`frontend/src/test/AdminDashboard.test.tsx`)
- Validates the `Ward Hotspots` admin tab, rendering hotspot cards, chronic alert tags (`🚨 Chronic Failure`), severity index meters, and coordinate tags.
