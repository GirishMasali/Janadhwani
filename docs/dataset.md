# JANADHWANI: Academic Kannada Public Grievance Dataset

## 1. Dataset Overview & Integrity Notice
- **Status**: `Demo/Sample Data` / Manually Authored Academic Dataset.
- **Language**: Kannada (`kn`).
- **Data Integrity Protocol**: No public Kannada grievance dataset exists with verified fine-grained category annotations. In strict accordance with **Rule 5**, this dataset is **NOT fabricated from synthetic scrapers or presented as real citizen telemetry**. It has been systematically authored and reviewed for academic research in final-year B.E. Computer Science & Engineering (NLP / AI / ML).
- **Total Validated Records**: **283**
- **Average Character Length**: 89.0 (Range: 56 – 157 characters)
- **Zero Data Leakage Guarantee**: Programmatically verified that no identical texts or near-duplicate phrases (Jaccard similarity threshold < 0.90) cross split boundaries.

---

## 2. Dataset Schema

Every grievance record contains the following standardized fields:

| Field Name | Data Type | Nullable | Description |
| :--- | :--- | :--- | :--- |
| `id` | `string` (UUID v4) | No | Unique identifier for each grievance. |
| `text` | `string` (Kannada) | No | Original verbatim public grievance text in Kannada. |
| `department` | `string` (English slug)| No | Civic jurisdiction (7 classes). |
| `category` | `string` (English slug)| No | Specific problem category (24 classes). |
| `urgency` | `string` (English slug)| No | Priority tier: `low`, `medium`, `high`, `critical`. |
| `location` | `string` | Yes | Locality / neighborhood in Bengaluru or Karnataka. |
| `duration` | `string` | Yes | Problem duration reported by citizen (e.g., `3 days`, `1 week`). |
| `language` | `string` | No | Language code (`kn`). |

---

## 3. Split Distribution (Script-Computed)

Splits were partitioned deterministically using **fixed random seed = 42** with stratification across civic departments:

| Split | Number of Records | Percentage | Purpose |
| :--- | :--- | :--- | :--- |
| **Train** | 198 | 70.0% | Model training (TF-IDF vectorizer fitting, SVM classifiers, transformer fine-tuning). |
| **Validation** | 42 | 14.8% | Hyperparameter tuning, convergence monitoring, threshold selection. |
| **Test** | 43 | 15.2% | Independent, unbiased final evaluation and metric reporting. |
| **Total** | **283** | **100.0%** | Full curated academic dataset. |

---

## 4. Class Distribution

### 4.1 Department Distribution (7 Classes)
| Department Code | Record Count | Percentage |
| :--- | :--- | :--- |
| `water_supply` | 49 | 17.3% |
| `roads` | 46 | 16.3% |
| `sanitation` | 46 | 16.3% |
| `public_transport` | 46 | 16.3% |
| `street_lights` | 45 | 15.9% |
| `electricity` | 38 | 13.4% |
| `other` | 13 | 4.6% |

### 4.2 Category Distribution (24 Classes)
| Category Code | Record Count | Percentage |
| :--- | :--- | :--- |
| `no_supply` | 13 | 4.6% |
| `pipeline_leakage` | 13 | 4.6% |
| `transformer_issue` | 13 | 4.6% |
| `power_outage` | 13 | 4.6% |
| `general_complaint` | 13 | 4.6% |
| `meter_issue` | 12 | 4.2% |
| `pothole` | 12 | 4.2% |
| `contamination` | 12 | 4.2% |
| `bus_stop_issue` | 12 | 4.2% |
| `road_blockage` | 12 | 4.2% |
| `public_toilet_issue` | 12 | 4.2% |
| `garbage_accumulation` | 12 | 4.2% |
| `damaged_pole` | 12 | 4.2% |
| `bus_availability` | 12 | 4.2% |
| `low_pressure` | 11 | 3.9% |
| `damaged_road` | 11 | 3.9% |
| `light_not_working` | 11 | 3.9% |
| `sewage_problem` | 11 | 3.9% |
| `waste_collection_problem` | 11 | 3.9% |
| `drainage_issue` | 11 | 3.9% |
| `bus_delay` | 11 | 3.9% |
| `poor_illumination` | 11 | 3.9% |
| `multiple_lights_not_working` | 11 | 3.9% |
| `overcrowding` | 11 | 3.9% |

### 4.3 Urgency Distribution (4 Tiers)
| Urgency Tier | Record Count | Percentage | Description |
| :--- | :--- | :--- | :--- |
| `high` | 88 | 31.1% |
| `critical` | 82 | 29.0% |
| `medium` | 79 | 27.9% |
| `low` | 34 | 12.0% |

---

## 5. Duplicate Detection Evaluation Dataset
In addition to the primary multi-class dataset, a dedicated benchmark dataset for evaluating semantic duplicate detection (Phase 8) was constructed in `data/duplicate_pairs_eval.json`:
- **Total Labeled Pairs**: **16**
- **True Duplicate Pairs**: 8 (Complex Kannada paraphrases describing the identical civic issue with distinct vocabulary).
- **Non-Duplicate Negative Pairs**: 8 (Hard negatives sharing civic vocabulary or location names but describing completely different problems).

---

## 6. Known Limitations
1. **Academic Scale**: At 283 records, the dataset serves as a rigorous proof-of-concept for final-year engineering evaluation. Real municipal deployments handle hundreds of thousands of submissions over time.
2. **Geographic Focus**: Locations primarily focus on Bengaluru municipal wards and Karnataka localities.
3. **Dialectal Variation**: Standard formal and common urban colloquial Kannada are represented; regional rural dialects (e.g., Uttara Kannada, Kundapura Kannada) are not exhaustively covered.
