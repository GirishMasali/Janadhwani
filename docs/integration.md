# End-to-End Integration & Pipeline Wiring (Phase 15)

## 1. Architectural Integration Overview

**Phase 15 (End-to-End Integration & Pipeline Wiring)** brings together all modular subsystems developed across Phases 1 through 14 into a cohesive, synchronous, production-ready public grievance intelligence and routing platform.

```
+---------------------------------------------------------------------------------------------------------+
|                                    JANADHWANI END-TO-END PIPELINE                                       |
+---------------------------------------------------------------------------------------------------------+
|                                                                                                         |
|   1. CITIZEN INGESTION                                                                                  |
|      - Voice Input: MediaRecorder -> POST /api/speech/transcribe -> Direct Kannada Text                |
|      - Text Input:  Direct Kannada UTF-8 Grievance Description                                          |
|                                         |                                                               |
|                                         v                                                               |
|   2. PREPROCESSING & ENTITY EXTRACTION (Phase 4 & 13)                                                   |
|      - Storage Cleaning: Unicode NFC preservation via kannada_pipeline.storage_clean                    |
|      - Geospatial Gazetteer: Resolves Ward, Area, Centroid coordinates from Kannada inflected stems     |
|                                         |                                                               |
|                                         v                                                               |
|   3. MULTI-TASK AI INTELLIGENCE TRIAGE (Phase 6, 7, 8, 9)                                               |
|      - Department Classifier: TF-IDF + Calibrated LinearSVC (or IndicBERT)                              |
|      - Category Classifier: Conditioned on predicted department code                                    |
|      - Urgency Classifier: ML prediction + Deterministic Life-Safety Critical Hazard Overrides           |
|      - Duplicate Detection: Multilingual Sentence Transformers + Proximity + Cluster Linking            |
|      - Bilingual Summarization: Extractive Kannada TextRank + Structured English Executive Brief         |
|                                         |                                                               |
|                                         v                                                               |
|   4. RELATIONAL PERSISTENCE (Phase 2 & 3)                                                               |
|      - Auto-resolves Department & Category Foreign Keys                                                 |
|      - Persists Complaint with Classified Urgency, Summaries, and Cluster ID                             |
|      - Records Initial Chronological Audit History Entry                                                |
|      - Records Pairwise Duplicate Relations for detected cluster matches                                |
|                                         |                                                               |
|                                         v                                                               |
|   5. ADMINISTRATIVE INTELLIGENCE & TRACKING (Phase 10, 11, 12, 13)                                       |
|      - Live Admin Dashboard: Instant Departmental Breakdown & Distress Ranking                          |
|      - Real-time Hotspots: Spatial Severity Index & Chronic Failure Highlighting                        |
|      - Citizen Stepper: Bilingual Timeline Tracking by Unique Identifier                                |
|                                                                                                         |
+---------------------------------------------------------------------------------------------------------+
```

---

## 2. End-to-End Complaint Lifecycle Sequence

```mermaid
sequenceDiagram
    autonumber
    actor Citizen as Citizen / User
    participant Frontend as React Citizen UI
    participant API as FastAPI Router (/api/complaints)
    participant Preprocessor as Kannada NLP Preprocessor
    participant AI as AIServicePipeline Orchestrator
    participant DB as PostgreSQL / SQLite Database
    actor Officer as Municipal Officer

    Citizen->>Frontend: Speaks Kannada Grievance or Types Text
    alt Audio Input
        Frontend->>API: POST /api/speech/transcribe (Audio Binary)
        API-->>Frontend: Transcribed Kannada Text (U+0C80..U+0CFF)
    end
    Frontend->>API: POST /api/complaints (Payload in Kannada)
    API->>Preprocessor: storage_clean() & extract_from_text()
    Preprocessor-->>API: Cleaned Text, Ward, Area, Lat, Long
    API->>AI: analyze_complaint(id, text, ward, area)
    activate AI
    AI->>AI: Predict Department (LinearSVC / IndicBERT)
    AI->>AI: Predict Category (Contextualized)
    AI->>AI: Predict Urgency (Safety Rule Overrides)
    AI->>AI: Semantic Duplicate Embedding & Proximity Check
    AI->>AI: Bilingual TextRank (KN) & Structured Brief (EN)
    AI-->>API: Full Analysis Bundle
    deactivate AI
    API->>DB: Query Department & Category IDs by Code
    API->>DB: INSERT into complaints (department_id, category_id, urgency, summaries, cluster_id)
    API->>DB: INSERT into complaint_status_history (submitted, AI triage comment)
    alt Duplicate Detected
        API->>DB: INSERT into duplicate_relations (similarity_score)
    end
    DB-->>API: Persisted Complaint Entity
    API-->>Frontend: HTTP 201 Created (Tracking ID, Full AI Analysis)
    Frontend-->>Citizen: Official Tracking Confirmation (JD-2026-XXXX)

    Note over Officer,DB: Administrative Resolution Phase
    Officer->>API: PATCH /api/complaints/{id}/status (in_progress / resolved)
    API->>DB: UPDATE complaints.status & INSERT status_history
    DB-->>API: Updated Record
    API-->>Officer: Updated Complaint Detail Response
```

---

## 3. Database Foreign Key Resolution Mechanics

In early prototypes (Phase 3), grievances were accepted with unassigned departments. In Phase 15, `ComplaintService.create_complaint` dynamically links predicted string codes to primary keys in the relational database:

```python
# 1. Resolve Department
dept_res = await db.execute(select(Department).filter(Department.code == dept_code))
dept_row = dept_res.scalar_one_or_none()
if dept_row:
    dept_id = dept_row.id
    # 2. Resolve Category under that Department
    cat_res = await db.execute(
        select(Category).filter(
            Category.code == cat_code,
            Category.department_id == dept_row.id
        )
    )
    cat_row = cat_res.scalar_one_or_none()
    if cat_row:
        cat_id = cat_row.id
```

This guarantees:
1. Every newly created grievance is immediately indexed by department and category.
2. The Admin Executive Dashboard (`GET /api/dashboard/departments` and `GET /api/dashboard/categories`) updates in real-time without manual intervention.
3. Filtering queries (`GET /api/complaints?department_id=1&urgency=critical`) return newly registered issues immediately.

---

## 4. Life-Safety Critical Hazard Elevation

Under municipal guidelines, issues posing imminent risk to human life (such as fallen live high-voltage electric wires, exposed manholes on major roads, or waterborne epidemic outbreaks) cannot wait for standard priority queues.

The integrated pipeline enforces deterministic safety rules:
- Even if an ML model predicts `medium` urgency due to sentence brevity, regex safety rules inspect for high-risk stems (`ವಿದ್ಯುತ್ ತಂತಿ ತುಂಡಾಗಿ`, `ಕರೆಂಟ್ ಶಾಕ್`, `ಬೆಂಕಿ`, `ಮಕ್ಕಳಿಗೆ ಜೀವಭಯ`).
- When triggered, urgency is elevated to `critical`.
- The audit record notes the safety rule override, alerting the dispatch engineer immediately.

---

## 5. Viva Voce Examination Questions & Answers

**Q1: How does the system ensure loose coupling between individual AI models while providing a unified API?**
> We use the **Facade / Orchestrator Pattern** implemented in `AIServicePipeline` (`backend/app/services/ai_pipeline.py`). The REST endpoint and database services interact solely with `ai_pipeline.analyze_complaint()`. Beneath this interface, individual components (TF-IDF vectorizer, Calibrated LinearSVC, Sentence-Transformers, TextRank, and Gazetteer) execute independently. If one component (such as heavy transformer weights) is unavailable, it gracefully falls back to deterministic heuristics without crashing the core submission pipeline.

**Q2: What happens if a database is not yet seeded with departments when a complaint arrives?**
> The foreign key resolution is designed to be **fault-tolerant**. If the `departments` table is empty (e.g. in minimal unit testing), `dept_row` evaluates to `None`, allowing `department_id` to remain `NULL` on the database row while preserving predicted strings in the AI analysis response and status history comment. Once tables are seeded, keys are resolved automatically.

**Q3: How does direct Kannada NLP prevent translation loss during routing?**
> In traditional municipal systems, Kannada text is passed through Google Translate or similar generic APIs before English classification. Colloquial phrases like *"ಕರೆಂಟ್ ಹೋಗಿದೆ"* (power cut) or municipal terms like *"ರಾಜಕಾಲುವೆ"* (stormwater drain) often suffer severe translation distortion, routing complaints to the wrong department (e.g., Water Supply instead of Electricity). In Janadhwani, classification, urgency detection, and summarization operate directly on native Kannada tokens, ensuring zero translation semantic loss.
