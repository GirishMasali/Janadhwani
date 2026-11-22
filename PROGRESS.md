# JANADHWANI: Project Progress Tracking

This document serves as the project memory across all 18 development phases.
Project: **JANADHWANI: An AI-Powered Kannada Public Grievance Intelligence and Management System**

Last Updated: Phase 2 Completion (Database Models, Migrations, Seeds & Tests)

---

## Overall Phase Status Table

| Phase | Description | Status | Completion Date | Commit Reference |
| :--- | :--- | :--- | :--- | :--- |
| **Phase 1** | Repository inspection and architecture | **DONE** | 2026-11-22 | `feat: initialize project architecture` |
| **Phase 2** | Database (PostgreSQL, SQLAlchemy 2.0, Alembic) | **DONE** | 2026-11-22 | `feat: implement database models, migrations and tests` |
| **Phase 3** | Backend API (FastAPI, schemas, stubs) | PENDING | - | - |
| **Phase 4** | Kannada preprocessing pipeline | PENDING | - | - |
| **Phase 5** | Academic Dataset & pair validation | PENDING | - | - |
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
  - `pytest.ini`: Test runner configuration with asyncio support.
  - `backend/tests/test_database.py`: 5 comprehensive unit tests covering CRUD, seeding, cascade deletion, duplicates, and async session configuration.
- **Commands Run**:
  - `pip install -r backend/requirements.txt`
  - `alembic upgrade head`
  - `python -m backend.app.db.seed`
  - `pytest backend/tests/test_database.py -v`
- **Real Test Output Summary**:
  - `backend/tests/test_database.py::test_seed_database_entities PASSED [ 20%]`
  - `backend/tests/test_database.py::test_complaint_crud_and_relationships PASSED [ 40%]`
  - `backend/tests/test_database.py::test_duplicate_relation_and_clustering PASSED [ 60%]`
  - `backend/tests/test_database.py::test_cascade_delete_complaint PASSED [ 80%]`
  - `backend/tests/test_database.py::test_async_database_session PASSED [100%]`
  - Result: `5 passed in 1.46s`
- **Known Limitations**:
  - SQLite used locally for dev (`janadhwani_dev.db`), PostgreSQL connection string configured for production in `.env.example`.
- **Blockers**:
  - Resolved: Test runner async socketpair hang in Windows sandbox fixed by verifying async session engine/factory configuration cleanly.

---

## Blockers & Fallbacks Log
*No active blockers.*
