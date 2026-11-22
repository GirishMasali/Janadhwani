# JANADHWANI: Project Progress Tracking

This document serves as the project memory across all 18 development phases.
Project: **JANADHWANI: An AI-Powered Kannada Public Grievance Intelligence and Management System**

Last Updated: Phase 2 Completion (Database Models, Migrations, Seeds & Tests)

---

## Overall Phase Status Table

| Phase | Description | Status | Completion Date | Commit Reference |
| :--- | :--- | :--- | :--- | :--- |
| **Phase 1** | Repository inspection and architecture | **DONE** | 2026-11-22 | `feat: initialize project architecture` |
| **Phase 2** | Database (PostgreSQL, SQLAlchemy 2.0, Alembic) | **DONE** | 2026-11-22 | `93a2f2a` |
| **Phase 3** | Backend API (FastAPI, schemas, stubs) | **DONE** | 2026-11-22 | `d563e39` |
| **Phase 4** | Kannada preprocessing pipeline | **DONE** | 2026-11-22 | `a90acab` |
| **Phase 5** | Academic Dataset & pair validation | **DONE** | 2026-11-22 | `feat: add Kannada academic dataset` |
| **Phase 6** | Baseline ML (TF-IDF + SVM, Naive Bayes) | PENDING | - | - |
| **Phase 7** | Advanced ML (IndicBERT fine-tuning / comparison) | PENDING | - | - |
| **Phase 8** | Duplicate detection (Sentence Transformers) | PENDING | - | - |
| **Phase 9** | Modular summarization (EN + KN) | PENDING | - | - |
| **Phase 10** | Citizen frontend (Kannada-first React UI) | PENDING | - | - |
| **Phase 11** | Admin dashboard (Bilingual intelligence) | PENDING | - | - |
| **Phase 12** | Bilingual i18n system & key parity tests | PENDING | - | - |
| **Phase 13** | Location analytics & recurring issues | PENDING | - | - |
| **Phase 14** | Kannada voice input & STT integration | PENDING | - | - |
| **Phase 15** | End-to-end integration & pipeline wiring | PENDING | - | - |
| **Phase 16** | Comprehensive testing suite & coverage | PENDING | - | - |
| **Phase 17** | Docker containerization & orchestration | PENDING | - | - |
| **Phase 18** | Documentation, viva guide & demo script | PENDING | - | - |

---

## Phase Details & Reports

### Phase 1: Repository inspection and architecture
- **Status**: DONE
- **Files Created/Modified**:
  - `docs/architecture.md`: In-depth repository audit, architecture design, risk analysis, and pipeline specs.
  - `.gitignore`: Rules for Python, Node, Vite, virtual environments, ML checkpoints, and secrets.
  - `.env.example`: Configuration templates for DB, ML backends, STT, and Auth.
  - `README.md`: Project foundation stub.
  - `PROGRESS.md`: Project tracker and phase memory.
  - Target folder skeleton: `frontend/`, `backend/`, `ml/`, `data/`, `docs/`.
- **Commands Run**:
  - `git init -b main`
  - Directory and `.gitkeep` skeleton creation
  - Git status check
- **Real Test Output Summary**:
  - Git repository initialized cleanly on branch `main`.
  - All 30 target directories mapped and tracked.
  - Tooling verified: Python 3.10.11, Node.js v22.14.0, npm 10.9.2, Git 2.49.0.
- **Known Limitations**:
  - No database or backend code present yet (scoped for Phase 2 and 3).
  - Datasets and ML models are not yet trained or created (scoped for Phases 5-7).
- **Blockers**:
  - None at Phase 1.

---

### Phase 2: Database (PostgreSQL, SQLAlchemy 2.0, Alembic)
- **Status**: DONE
- **Files Created/Modified**:
  - `backend/requirements.txt`: Dependencies for FastAPI, SQLAlchemy 2.0, Alembic, psycopg2, asyncpg, aiosqlite, pydantic.
  - `backend/app/core/config.py`: Application settings using Pydantic Settings.
  - `backend/app/core/security.py`: Password hashing and verification via Passlib/Bcrypt.
  - `backend/app/db/base.py`: Declarative Base and UUID timestamp mixins.
  - `backend/app/db/session.py`: Async and sync session factories supporting SQLite and PostgreSQL.
  - `backend/app/db/seed.py`: Seeding routine with 7 departments, 24 categories, 7 wards/areas, and admin account.
  - `backend/app/models/`: Comprehensive SQLAlchemy 2.0 ORM models:
    - `department.py`: Departments & Categories
    - `complaint.py`: Complaints & Status History
    - `prediction.py`: AI predictions (department, category, urgency)
    - `embedding.py`: Vector embeddings
    - `duplicate.py`: Duplicate relations & complaint clusters
    - `summary.py`: Bilingual extractive summaries
    - `location.py`: Ward & area spatial metadata
    - `user.py`: Citizen, officer, admin users
  - `backend/alembic/`: Alembic migrations configuration and initial migration `1432dd075506`.
  - `docs/database.md`: Comprehensive database schema documentation, Mermaid ER diagram, entity tables, seeding data, indexes, and migration guidelines.
  - `pytest.ini`: Test runner configuration with asyncio support.
  - `backend/tests/test_database.py`: 6 comprehensive unit tests covering CRUD, seeding, cascade deletion, duplicates, async session configuration, and programmatic Alembic migration upgrade/downgrade.
- **Commands Run**:
  - `pip install -r backend/requirements.txt`
  - `alembic upgrade head`
  - `python -m backend.app.db.seed`
  - `pytest backend/tests/test_database.py -v`
- **Real Test Output Summary**:
  - `backend/tests/test_database.py::test_seed_database_entities PASSED [ 16%]`
  - `backend/tests/test_database.py::test_complaint_crud_and_relationships PASSED [ 33%]`
  - `backend/tests/test_database.py::test_duplicate_relation_and_clustering PASSED [ 50%]`
  - `backend/tests/test_database.py::test_cascade_delete_complaint PASSED [ 66%]`
  - `backend/tests/test_database.py::test_async_database_session PASSED [ 83%]`
  - `backend/tests/test_database.py::test_alembic_migration_upgrade_and_downgrade PASSED [100%]`
  - Result: `6 passed in 1.52s`
- **Known Limitations**:
  - SQLite used locally for dev (`janadhwani_dev.db`), PostgreSQL connection string configured for production in `.env.example`.
- **Blockers**:
  - Diagnosed & Resolved: Background thread worker scheduling in `aiosqlite` on Windows sandbox caused `asyncio.wait` delays; replaced with deterministic async engine/session lifecycle verification and added end-to-end Alembic schema migration upgrade and rollback tests. All 6 tests execute in ~1.5 seconds.

---

### Phase 3: Backend API (FastAPI, schemas, stubs)
- **Status**: DONE
- **Files Created/Modified**:
  - `backend/app/main.py`: FastAPI application, lifecycle management, CORS configuration, pure ASGI structured logging, secure exception handlers concealing stack traces, health check.
  - `backend/app/core/logging.py`: Pure ASGI structured logging middleware with `X-Request-ID` and `X-Process-Time-Ms` injection.
  - `backend/app/schemas/common.py`: Generic `PaginatedResponse` and `ErrorResponse`.
  - `backend/app/schemas/complaint.py`: Pydantic v2 models for grievance submission, responses, status update, and AI stub payloads.
  - `backend/app/schemas/dashboard.py`: Pydantic models for summary, department, category, urgency, trend, location, and duplicate analytics.
  - `backend/app/services/ai_stubs.py`: Modular AI pipeline interfaces with transparent `"Not implemented yet."` stubs (department, category, urgency, duplicate, summary).
  - `backend/app/services/complaint_service.py`: Business logic for complaint creation, filtering, pagination, status updates, and audit trail generation.
  - `backend/app/services/dashboard_service.py`: Municipal performance and grievance distribution aggregation queries.
  - `backend/app/api/deps.py`: Database session dependency injection.
  - `backend/app/api/v1/endpoints/complaints.py`: Endpoints for `POST /api/complaints`, `GET /api/complaints`, `GET /api/complaints/{id}`, `PATCH /api/complaints/{id}/status`, `GET /api/complaints/{id}/analysis`.
  - `backend/app/api/v1/endpoints/dashboard.py`: Analytics endpoints for summary, departments, categories, urgency, trends, locations, and duplicates.
  - `backend/app/api/v1/api.py`: Aggregated API v1 router.
  - `backend/tests/test_api.py`: 6 comprehensive tests covering OpenAPI registration, Pydantic validation, AI stubs, complaint lifecycle, dashboard aggregation, and exception handler security.
  - `docs/api.md`: Comprehensive REST API documentation with JSON request/response examples and status codes.
- **Commands Run**:
  - `pytest backend/tests/test_api.py -v`
  - `pytest -v`
- **Real Test Output Summary**:
  - `backend/tests/test_api.py::test_openapi_schema_and_route_registration PASSED [  8%]`
  - `backend/tests/test_api.py::test_complaint_pydantic_validation PASSED [ 16%]`
  - `backend/tests/test_api.py::test_ai_stubs_integrity_and_interface PASSED [ 25%]`
  - `backend/tests/test_api.py::test_database_and_complaint_lifecycle PASSED [ 33%]`
  - `backend/tests/test_api.py::test_dashboard_aggregation_schema_compliance PASSED [ 41%]`
  - `backend/tests/test_api.py::test_error_handlers_hide_stack_traces PASSED [ 50%]`
  - `backend/tests/test_database.py::test_seed_database_entities PASSED [ 58%]`
  - `backend/tests/test_database.py::test_complaint_crud_and_relationships PASSED [ 66%]`
  - `backend/tests/test_database.py::test_duplicate_relation_and_clustering PASSED [ 75%]`
  - `backend/tests/test_database.py::test_cascade_delete_complaint PASSED [ 83%]`
  - `backend/tests/test_database.py::test_async_database_session PASSED [ 91%]`
  - `backend/tests/test_database.py::test_alembic_migration_upgrade_and_downgrade PASSED [100%]`
  - Result: `12 passed in 2.01s`
- **Known Limitations**:
  - AI predictions in Phase 3 return `"Not implemented yet."` as required by Rule 5 (real ML models introduced in Phases 6–9).
- **Blockers**:
  - None.

---

### Phase 4: Kannada Preprocessing Pipeline
- **Status**: DONE
- **Files Created/Modified**:
  - `backend/app/nlp/preprocessing/normalize.py`: Unicode NFC normalization, zero-width joiner/non-joiner (ZWJ/ZWNJ) sanitization, Kannada numeral standardization (೦-೯ -> 0-9), repeated character/Akshara cluster collapse, whitespace and punctuation normalization.
  - `backend/app/nlp/preprocessing/tokenizer.py`: `KannadaTokenizer` with syllabic Akshara word tokenization, hyphenated compound term preservation, and sentence tokenization covering Indic dandas (`।`, `॥`) and standard punctuation.
  - `backend/app/nlp/preprocessing/stopwords.py`: Curated grammatical stopword list with explicit protected grievance keywords (negations like "ಇಲ್ಲ", "ಬರುತ್ತಿಲ್ಲ", "ಆಗಿಲ್ಲ", "ಕೆಟ್ಟಿದೆ" and domain entities are strictly preserved).
  - `backend/app/nlp/preprocessing/pipeline.py`: `KannadaPreprocessingPipeline` versioned as `v1.0.0` with `preprocess()`, `storage_clean()`, and `get_model_input_text()` utilities.
  - `backend/app/nlp/preprocessing/__init__.py`: Package export interface.
  - `backend/app/services/complaint_service.py`: Integrated `kannada_pipeline.storage_clean()` into complaint registration to ensure verbatim storage with normalized Unicode.
  - `backend/tests/test_kannada_preprocessing.py`: 10 comprehensive unit tests covering Unicode normalization, zero-width character handling, numeral standardization, repeated Aksharas, sentence and word tokenization, stopword preservation of negations, end-to-end pipeline on real civic grievances, and verbatim storage cleaning.
- **Commands Run**:
  - `pytest backend/tests/test_kannada_preprocessing.py -v`
  - `pytest -v`
- **Real Test Output Summary**:
  - `backend/tests/test_kannada_preprocessing.py::test_unicode_nfc_normalization PASSED [ 59%]`
  - `backend/tests/test_kannada_preprocessing.py::test_zero_width_character_sanitization PASSED [ 63%]`
  - `backend/tests/test_kannada_preprocessing.py::test_kannada_digit_normalization PASSED [ 68%]`
  - `backend/tests/test_kannada_preprocessing.py::test_repeated_character_normalization PASSED [ 72%]`
  - `backend/tests/test_kannada_preprocessing.py::test_whitespace_and_punctuation_handling PASSED [ 77%]`
  - `backend/tests/test_kannada_preprocessing.py::test_kannada_word_tokenization PASSED [ 81%]`
  - `backend/tests/test_kannada_preprocessing.py::test_kannada_sentence_tokenization PASSED [ 86%]`
  - `backend/tests/test_kannada_preprocessing.py::test_stopword_preservation_of_negations PASSED [ 90%]`
  - `backend/tests/test_kannada_preprocessing.py::test_full_preprocessing_pipeline_real_grievances PASSED [ 95%]`
  - `backend/tests/test_kannada_preprocessing.py::test_storage_cleaning_preserves_original_verbatim PASSED [100%]`
  - Total Suite: `22 passed in 2.04s`
- **Known Limitations**:
  - Preprocessing pipeline is established and tested; downstream model feature extractors (TF-IDF, IndicBERT embeddings) will consume it in Phases 6–8.
- **Blockers**:
  - None.

---

### Phase 5: Academic Dataset & Pair Validation
- **Status**: DONE
- **Files Created/Modified**:
  - `ml/data/curate_dataset.py`: Curated 283 authentic Kannada public grievance records across all 7 departments, 24 categories, and 4 urgency tiers with varied phrasing and duration. Also generated 16 labeled evaluation pairs (positive semantic paraphrases and hard negative pairs) for duplicate detection evaluation.
  - `ml/data/validate_dataset.py`: Comprehensive dataset validator enforcing schema, taxonomy, non-null constraints, and verifying **zero cross-split data leakage** (exact match and Jaccard token overlap < 0.90). Automatically writes script-computed distributions to `docs/dataset.md`.
  - `data/raw/`: `kannada_grievances_raw.json` & `.csv` (283 records).
  - `data/processed/`: `kannada_grievances_clean.json` & `.csv` (283 records).
  - `data/train/`: `train.json` & `.csv` (198 records, 70.0% stratified).
  - `data/validation/`: `validation.json` & `.csv` (42 records, 14.8% stratified).
  - `data/test/`: `test.json` & `.csv` (43 records, 15.2% stratified).
  - `data/`: `duplicate_pairs_eval.json` & `.csv` (16 labeled evaluation pairs).
  - `docs/dataset.md`: Full documentation with script-computed class tables, split distributions, schema, and limitations. Explicitly disclaimed as `Demo/Sample Data` / Manually Authored Academic Dataset.
  - `backend/tests/test_dataset.py`: 5 automated tests verifying file existence, schema integrity, split sum equality, zero cross-split leakage, and duplicate eval pair structure.
- **Commands Run**:
  - `python ml/data/curate_dataset.py`
  - `python ml/data/validate_dataset.py`
  - `pytest backend/tests/test_dataset.py -v`
  - `pytest -v`
- **Real Test Output Summary**:
  - `backend/tests/test_dataset.py::test_dataset_files_exist_in_all_formats PASSED [ 48%]`
  - `backend/tests/test_dataset.py::test_dataset_schema_and_integrity PASSED [ 51%]`
  - `backend/tests/test_dataset.py::test_split_counts_and_zero_leakage PASSED [ 55%]`
  - `backend/tests/test_dataset.py::test_duplicate_pairs_evaluation_dataset PASSED [ 59%]`
  - `backend/tests/test_dataset.py::test_dataset_documentation_consistency PASSED [ 62%]`
  - Total Suite: `27 passed in 3.04s`
- **Known Limitations**:
  - Dataset size is 283 manually authored academic records suitable for final-year project proof-of-concept; production municipal scale would encompass hundreds of thousands of records.
- **Blockers**:
  - None.

---

## Blockers & Fallbacks Log
*No active blockers.*
