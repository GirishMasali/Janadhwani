# JANADHWANI: System Architecture & Design Document

## 1. Executive Summary
**JANADHWANI** (ಜನಧ್ವನಿ - Voice of the People) is an AI-powered Kannada public grievance intelligence and management system built as a final-year B.E. CSE project. The system addresses critical linguistic barriers in digital civic governance by enabling Kannada-speaking citizens to file grievances natively via text or voice, while automatically classifying, prioritizing, deduplicating, summarizing, and geocoding issues for administrative decision-making.

---

## 2. Core Non-Negotiable Architecture Principles

1. **Direct Kannada NLP Pipeline**:
   - The NLP/ML models process native Kannada directly.
   - **No translation to English** occurs prior to or inside the classification, urgency, or duplicate detection pipeline.
2. **Language Governance**:
   - **Citizen UI**: Kannada-first (`kn` primary).
   - **Admin Dashboard**: Bilingual (`English | ಕನ್ನಡ` runtime toggle).
   - **Internal Data & APIs**: Database schemas, column names, ML categorical labels, API paths, and internal logs are strictly English for standardization.
3. **Data Integrity & Honesty**:
   - No fabricated benchmarks, dataset counts, or synthetic evaluation metrics.
   - Explicit tags are maintained: `Not yet evaluated.` / `Demo/Sample Data.` / `Not implemented yet.`
4. **Resilience & Graceful Degradation**:
   - Every AI component (ML classification, embeddings, STT, summarization) is encapsulated behind robust fallback mechanisms. If an AI service fails, the complaint is safely ingested and routed without crashing the platform.

---

## 3. End-to-End Pipeline Architecture

```
+-----------------------------------------------------------------------------------+
|                               CITIZEN INTERFACE                                   |
|   - Kannada Text Input                                                            |
|   - Kannada Voice Input (Audio -> Client-side / Backend ASR Transcription)       |
|   - Location & Metadata (Optional GPS, Ward, Area)                                |
+------------------------------------------+----------------------------------------+
                                           | HTTP POST /api/complaints
                                           v
+-----------------------------------------------------------------------------------+
|                             BACKEND INGESTION LAYER                               |
|   1. Request Validation (FastAPI + Pydantic v2)                                   |
|   2. Language Identification & Storage Normalization                              |
|   3. Kannada NLP Preprocessing Pipeline                                           |
|      - Unicode normalization (NFC)                                                |
|      - Zero-width character handling (ZWJ \u200D / ZWNJ \u200C)                   |
|      - Kannada tokenization & punctuation cleaning                                |
+--------------------+---------------------+--------------------+-------------------+
                     |                     |                    |
                     v                     v                    v
+-------------------------+ +-------------------------+ +---------------------------+
|    DEPARTMENT MODEL     | |     CATEGORY MODEL      | |      URGENCY ENGINE       |
| - TF-IDF + SVM Baseline | | - TF-IDF + SVM Baseline | | - Hybrid ML Classifier    |
| - IndicBERT (Advanced)  | | - IndicBERT (Advanced)  | | - Rule-based safety &     |
| - 7 civic departments   | | - Granular civic issues | |   duration heuristic fallback
+-------------------------+ +-------------------------+ +---------------------------+
                     |                     |                    |
                     +---------------------+--------------------+
                                           |
                                           v
+-----------------------------------------------------------------------------------+
|                        INTELLIGENCE & RESOLUTION LAYER                            |
|   1. Semantic Embedding & Duplicate Detection                                     |
|      - Multilingual Sentence Transformers (paraphrase-multilingual-MiniLM / LaBSE)|
|      - Cosine similarity comparison against active department complaints          |
|      - Duplicate relationship linking and cluster identification                   |
|   2. Summarization Engine                                                         |
|      - Deterministic structured extractive fallback (EN + KN)                     |
|      - Preserves core issue, location, duration, and urgency indicators           |
|   3. Geocoding & Recurring Issue Analytics                                        |
|      - Ward & area aggregation                                                    |
|      - Geographic hot-spotting & multi-complaint clustering                       |
+------------------------------------------+----------------------------------------+
                                           |
                                           v
+-----------------------------------------------------------------------------------+
|                           PERSISTENCE LAYER (PostgreSQL)                          |
|   - complaints, predictions, embeddings, duplicates, clusters, history, locations  |
+------------------------------------------+----------------------------------------+
                                           |
                                           v
+-----------------------------------------------------------------------------------+
|                                 ADMIN DASHBOARD                                   |
|   - Bilingual (English / ಕನ್ನಡ)                                                   |
|   - Triage, Search, Filtering, Urgency Escalation, Cluster Investigation          |
|   - Spatial and Ward-level Analytics                                              |
+-----------------------------------------------------------------------------------+
```

---

## 4. Component Assessment & Gap Analysis (Phase 1 Baseline)

| Component Area | Current Repository State | Target Implementation Plan | Architecture Risks & Mitigations |
| :--- | :--- | :--- | :--- |
| **Directory Structure** | Greenfield initialized with standardized layout | Full directory skeleton created (`frontend`, `backend`, `ml`, `data`, `docs`) | **Risk**: Inconsistent paths across environments. **Mitigation**: Rigid target structure enforced via `.gitkeep`. |
| **Database & ORM** | Not yet created | PostgreSQL 16 + SQLAlchemy 2.0 (Async) + Alembic migrations | **Risk**: Unindexed similarity queries slowing down ingestion. **Mitigation**: Add B-tree indexes on foreign keys, status, dates, and dedicated embedding tables. |
| **Backend API** | Not yet created | FastAPI application with dependency injection and Pydantic v2 schemas | **Risk**: High inference latency blocking the event loop. **Mitigation**: Models loaded once at application startup; run blocking inference in threadpool (`run_in_threadpool`). |
| **Kannada NLP** | Not yet created | Custom Kannada preprocessing (`normalize.py`, `tokenizer.py`, `stopwords.py`) | **Risk**: Indiscriminate stopword removal destroying contextual nuance. **Mitigation**: Domain-specific stopword list curated with civic grievance terms preserved. |
| **Dataset** | Not yet created | Academic manually authored Kannada dataset with stratified train/val/test splits and duplicate pairs | **Risk**: Data leakage between splits. **Mitigation**: Automated cross-split lexical and hash deduplication verification. |
| **ML Models** | Not yet created | TF-IDF + LinearSVC baseline with Naive Bayes comparison, followed by IndicBERT fine-tuning | **Risk**: Heavy transformer dependencies requiring GPU. **Mitigation**: Modular `MODEL_BACKEND=svm|indicbert` config defaulting to lightweight SVM. |
| **Frontend** | Not yet created | React 18 + Vite + TypeScript + TailwindCSS / Lucide icons + i18next | **Risk**: Hardcoded strings breaking bilingual experience. **Mitigation**: Strict i18n key-parity automated test suite. |

---

## 5. Technology Stack Specification

- **Frontend**: React 18, Vite, TypeScript, React Router 6, Recharts, i18next.
- **Backend**: Python 3.10+, FastAPI, Pydantic v2, SQLAlchemy 2.0 (AsyncPG), Alembic.
- **Database**: PostgreSQL 16.
- **NLP / ML**: scikit-learn, NumPy, pandas, sentence-transformers, Indic NLP library, HuggingFace Transformers (IndicBERT).
- **Speech**: HTML5 Web Audio API, integration with Indic ASR / AI4Bharat IndicWav2Vec with robust manual-entry fallback.
- **DevOps**: Docker, Docker Compose, Git.
