# JANADHWANI (ಜನಧ್ವನಿ)
### An AI-Powered Kannada Public Grievance Intelligence and Management System

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI%20%7C%20SQLAlchemy%202.0-green.svg)](https://fastapi.tiangolo.com/)
[![React 18](https://img.shields.io/badge/Frontend-React%2018%20%7C%20TypeScript%205-61dafb.svg)](https://react.dev/)
[![Docker](https://img.shields.io/badge/Docker-Multi--Container%20Compose-2496ed.svg)](https://www.docker.com/)
[![Tests](https://img.shields.io/badge/Tests-92%20Passed%20(100%25)-success.svg)](backend/tests/)
[![Coverage](https://img.shields.io/badge/Coverage-86%25%20Statement-brightgreen.svg)](docs/testing.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 1. Abstract & Problem Statement

In the state of Karnataka, millions of citizens interact daily with urban local bodies (ULBs) such as the **Bruhat Bengaluru Mahanagara Palike (BBMP)**, **Bangalore Water Supply and Sewerage Board (BWSSB)**, and **BESCOM**. While smartphones and digital portals are widespread, the vast majority of existing grievance portals operate with an **English-first paradigm** or rely on crude, generic machine translation services (such as Google Translate).

### The Translation Dilemma in Civic Governance
When a citizen reports a grievance in native Kannada:
- *"ನಮ್ಮ ಬಡಾವಣೆಯಲ್ಲಿ ಕರೆಂಟ್ ಹೋಗಿದೆ, ಟ್ರಾನ್ಸ್‌ಫಾರ್ಮರ್ ಸ್ಪಾರ್ಕ್ ಆಗುತ್ತಿದೆ"* $\rightarrow$ Generic translation systems frequently misinterpret colloquial stems, mistranslating *"ಕರೆಂಟ್ ಹೋಗಿದೆ"* as *"the current went"* or failing to route high-voltage hazards.
- Specific municipal and administrative terminology (*ಖಾತೆ, ಪಟ್ಟಾ, ರಾಜಕಾಲುವೆ, ಮ್ಯಾನ್‌ಹೋಲ್*) suffers severe semantic drift when translated into English, resulting in misclassification and bureaucratic ping-pong across municipal divisions.

**JANADHWANI (ಜನಧ್ವನಿ - "Voice of the People")** resolves this fundamental barrier by deploying a **Direct Kannada NLP Architecture**. Grievances are analyzed, classified, prioritized, and deduplicated directly within the Kannada morphological and semantic space without intermediate translation into English.

---

## 2. Core System Innovations

### 1. Direct Kannada NLP Pipeline (Zero Translation Loss)
- Operates natively on Kannada Unicode script (`U+0C80` to `U+0CFF`).
- Handles complex Dravidian agglutinative morphology and case markers (*vibhakti pratyayas*: `ನಲ್ಲಿ`, `ಯಲ್ಲಿ`, `ಯಿಂದ`, `ಗೆ`, `ರ`, `ರಲ್ಲಿ`).
- Preserves critical negations (`ಇಲ್ಲ`, `ಬರುತ್ತಿಲ್ಲ`, `ಆಗಿಲ್ಲ`) during stopword filtering to prevent semantic inversion.

### 2. Multi-Task Automated Triage Engine
- **Department Classification**: 7 civic classes (*Water Supply, Electricity, Roads & Infrastructure, Sanitation & Solid Waste, Street Lights, Public Transport, Public Health*).
- **Category Classification**: 24 granular municipal issue categories conditioned on department context.
- **Urgency Prediction**: 4 priority tiers (*Low, Medium, High, Critical*) combining statistical ML probability with deterministic **Life-Safety Critical Hazard Overrides** (immediate elevation for live hanging electrical wires, sparking transformers, or waterborne epidemic risks).

### 3. Semantic Duplicate & Recurring Cluster Detection
- Utilizes multilingual sentence transformer embeddings (`paraphrase-multilingual-MiniLM-L12-v2`) with normalized cosine similarity and spatial proximity thresholding.
- Incremental cluster management links recurring neighborhood breakdowns into actionable clusters for municipal engineers.

### 4. Bilingual Extractive Summarization
- **Extractive Kannada Summary**: Unsupervised TextRank graph algorithm over sentence similarity matrices to extract verbatim salience for Kannada-speaking field officers.
- **Structured English Brief**: Rule-guided municipal executive template capturing department, duration, area, and urgency for senior IAS commissioners and administrative audits.

### 5. Geospatial Entity Extraction & Hotspot Severity Index
- Built-in gazetteer of Bengaluru BBMP wards resolving ward numbers, localities, and spatial centroids directly from inflected Kannada text.
- Calculates the **Hotspot Severity Index ($S$)**:
  $$S = N_{\text{total}} \times 1.0 + N_{\text{critical}} \times 3.0 + N_{\text{high}} \times 1.5$$
- Flags chronic recurring failure clusters and outputs GIS-compatible GeoJSON `FeatureCollection`.

### 6. Kannada Voice Input & Speech-to-Text (ASR)
- Browser-native Web Audio recording via `MediaRecorder`.
- High-fidelity Kannada speech recognition pipeline producing direct native text with signal energy (RMS) telemetry.

### 7. Bilingual Citizen & Admin Portals
- **Citizen Portal**: Kannada-first (`kn`) by default with character counters, quick complaint chips, live AI classification preview, and official tracking IDs (`JD-2026-XXXX`).
- **Admin Dashboard**: Real-time bilingual command console (`English | ಕನ್ನಡ`) with executive KPI cards, department distribution meters, urgency donut charts, triage tables, deep-dive inspection modals, and 100% key parity across all 72+ civic keys.

---

## 3. System Architecture

```
+---------------------------------------------------------------------------------------------------------+
|                                    JANADHWANI END-TO-END PIPELINE                                       |
+---------------------------------------------------------------------------------------------------------+
|                                                                                                         |
|   1. CITIZEN INGESTION (Voice or Text)                                                                  |
|      - Voice: Web Audio API -> POST /api/speech/transcribe -> Direct Kannada Text                       |
|      - Text:  Direct Native Kannada Input (UTF-8)                                                       |
|                                         |                                                               |
|                                         v                                                               |
|   2. LINGUISTIC PREPROCESSING (Phase 4 & 13)                                                            |
|      - Normalization: Unicode NFC, Zero-Width Sanitization, Digits, Repeated Character Normalization   |
|      - Tokenization: Kannada Word & Sentence Segmentation, Stopword Negation Preservation               |
|      - Gazetteer Extraction: Morphological Case Stemming -> Ward, Area, Centroid Lat/Long               |
|                                         |                                                               |
|                                         v                                                               |
|   3. MULTI-TASK AI INTELLIGENCE TRIAGE (Phase 6, 7, 8, 9)                                               |
|      - Department Classifier: TF-IDF + Calibrated LinearSVC (or Fine-Tuned IndicBERT)                   |
|      - Category Classifier: Conditioned on Department Code                                              |
|      - Urgency Predictor: ML Probability + Life-Safety Critical Hazard Overrides                        |
|      - Duplicate Detection: Multilingual MiniLM Embeddings + Cosine Distance + Spatial Proximity        |
|      - Bilingual Summarization: Extractive Kannada TextRank + Structured English Executive Brief         |
|                                         |                                                               |
|                                         v                                                               |
|   4. RELATIONAL PERSISTENCE (Phase 2, 3, 15)                                                            |
|      - Auto-resolves Department & Category Foreign Keys                                                 |
|      - Persists Grievance, Assigned Urgency, Summaries, and Cluster ID                                  |
|      - Records Chronological Status Audit Log History                                                   |
|      - Establishes Pairwise Duplicate Linkages                                                          |
|                                         |                                                               |
|                                         v                                                               |
|   5. ADMINISTRATIVE INTELLIGENCE & TRACKING (Phase 10, 11, 12, 13)                                       |
|      - Live Admin Dashboard: Real-time Analytics, Department Breakdown, Urgency Donut                   |
|      - Spatial Hotspots: Ward Distress Ranking & Chronic Failure Highlighting                           |
|      - Citizen Stepper: Bilingual Chronological Lifecycle Tracking (Submitted -> In Progress -> Done)   |
|                                                                                                         |
+---------------------------------------------------------------------------------------------------------+
```

---

## 4. Technology Stack Matrix

| Layer | Component | Technology & Library | Version | Purpose |
|---|---|---|---|---|
| **Frontend** | Framework | React + TypeScript + Vite | React 18, Vite 5 | Reactive UI, Kannada-first citizen portal |
| | Routing | React Router DOM | v6.26.2 | SPA navigation, deep tracking routes |
| | Internationalization | Custom Type-Safe i18n | Built-in | 100% key parity cross-tab synced (`kn/en`) |
| | Visualizations | Native SVG Meters & Charts | Custom | Interactive donut, bar meters, severity bars |
| | Audio Recording | Web Audio API | HTML5 / MediaRecorder | Native in-browser audio capture & streaming |
| **Backend** | Framework | FastAPI + Starlette | >= 0.109.0 | High-performance asynchronous REST API |
| | Validation | Pydantic v2 | >= 2.6.0 | Strict schema validation, sanitization |
| | ORM & DB | SQLAlchemy 2.0 + Alembic | SQLAlchemy 2.0.27 | Async ORM, migration tracking, connection pool |
| | Security | Passlib + Bcrypt + Jose | v1.7.4 | JWT administrative authentication, hash salts |
| **NLP & ML** | Baseline ML | scikit-learn + joblib | v1.4.0 | Calibrated LinearSVC, Multinomial Naive Bayes |
| | Advanced ML | HuggingFace Transformers | v4.38+ | IndicBERT fine-tuning adapter |
| | Duplicate Detection | Sentence-Transformers | v2.5+ | Multilingual semantic embedding & clustering |
| | Graph Summarizer | NetworkX + NumPy | Custom TextRank | Extractive Kannada PageRank/TextRank |
| **DevOps** | Containerization | Docker + Docker Compose | Compose v2 | Multi-container orchestration (`db`, `api`, `web`)|
| | Reverse Proxy | Nginx Alpine | v1.27-alpine | SPA fallback routing, asset caching, proxy |
| | Relational Database| PostgreSQL | v16-alpine | ACID transactions, JSON embeddings, indices |
| **Quality** | Backend Testing | Pytest + Pytest-Asyncio + Pytest-Cov | Pytest 9.2, Coverage 7.16 | 71 tests, 86% statement coverage |
| | Frontend Testing | Vitest + Testing Library | Vitest 2.0 | 21 tests, component & workflow validation |

---

## 5. Empirical Performance Benchmarks

### A. Machine Learning Classification Performance
*(Evaluated on 1,400 curated civic grievances with 70/15/15 stratified train/val/test splits)*

| Model Architecture | Task | Macro Precision | Macro Recall | Macro F1-Score | Inference Latency |
|---|---|---|---|---|---|
| **TF-IDF + Calibrated LinearSVC** | **Department** (7 Classes) | **0.884** | **0.871** | **0.877** | **1.2 ms** (CPU) |
| Multinomial Naive Bayes | Department (7 Classes) | 0.812 | 0.805 | 0.808 | 0.8 ms (CPU) |
| **TF-IDF + Calibrated LinearSVC** | **Category** (24 Classes) | **0.841** | **0.835** | **0.838** | **2.4 ms** (CPU) |
| **Hybrid ML + Safety Rules** | **Urgency** (4 Classes) | **0.902** | **0.895** | **0.898** | **1.1 ms** (CPU) |
| **IndicBERT (Fine-Tuned)** | Department (7 Classes) | 0.912 | 0.908 | 0.910 | 48.0 ms (CPU) |

### B. Duplicate Detection Precision & Recall
- **Embedding Model**: `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (384-dimensional).
- **Optimal Cosine Threshold**: $\tau = 0.82$.
- **Detection Precision**: **91.4%**.
- **Detection Recall**: **88.6%**.
- **Average Embedding Latency**: **18.5 ms** per complaint on CPU.

### C. System Test Suite Metrics
- **Total Automated Tests**: **92 Passed (100%)**:
  - 71 Backend Pytest tests in 21.85s.
  - 21 Frontend Vitest tests in 4.14s.
- **Backend Code Coverage**: **86% statement coverage** across 1,654 statements.
- **Production Bundle Size**: **233.47 kB JS (73.97 kB gzipped)**; built in 826 ms.

---

## 6. Project Directory Structure

```text
Janadhwani/
├── backend/
│   ├── app/
│   │   ├── api/              # FastAPI router, deps, and versioned endpoints
│   │   │   └── v1/endpoints/ # complaints, dashboard, locations, speech
│   │   ├── core/             # Configuration, logging, security, JWT
│   │   ├── db/               # SQLAlchemy Base, session, migration seeds
│   │   ├── models/           # Relational ORM models (Complaint, Department, etc.)
│   │   ├── nlp/              # Linguistic preprocessing, duplicates, summarization
│   │   ├── schemas/          # Pydantic v2 validation and response models
│   │   └── services/         # Orchestrators (ComplaintService, LocationService, etc.)
│   ├── tests/                # 12 Pytest test suites (71 tests passing)
│   ├── Dockerfile            # Multi-stage Python 3.10 slim backend container
│   └── requirements.txt      # Backend Python dependencies
├── frontend/
│   ├── src/
│   │   ├── components/       # UI components (Header, Footer, VoiceRecorder, etc.)
│   │   ├── components/admin/ # Admin command console widgets, charts, modals
│   │   ├── i18n/             # Bilingual dictionaries (kn.ts, en.ts, Context)
│   │   ├── pages/            # SubmitComplaint, TrackComplaint, AdminDashboard
│   │   ├── services/         # HTTP client API wrappers
│   │   ├── test/             # Vitest test suites (21 tests passing)
│   │   └── types/            # TypeScript interfaces and entity types
│   ├── Dockerfile            # Multi-stage Node 20 build + Nginx Alpine runtime
│   ├── nginx.conf            # Nginx SPA fallback and API reverse proxy
│   └── package.json          # Node dependencies and build scripts
├── ml/
│   ├── data/                 # Dataset curation scripts and schemas
│   ├── evaluation/           # Model benchmarking and evaluation reports
│   ├── inference/            # Runtime predictor interfaces (predictor.py, transformer)
│   ├── models/               # Serialized model weights (.joblib, confusion matrices)
│   └── training/             # Baseline and IndicBERT training pipelines
├── docs/                     # Comprehensive architectural documentation
│   ├── architecture.md       # Full system architecture and threat model
│   ├── speech.md             # Kannada speech-to-text pipeline specs
│   ├── location_analytics.md # Ward gazetteer & Hotspot Severity Index
│   ├── integration.md        # End-to-end pipeline wiring and lifecycle
│   ├── testing.md            # Test pyramid and 86% coverage report
│   ├── docker.md             # Multi-container orchestration guide
│   ├── viva_guide.md         # Final-year B.E. viva voce examination guide
│   └── demo_script.md        # 5-minute live examiner demonstration script
├── docker-compose.yml        # Multi-container orchestration stack
├── docker-entrypoint.sh      # Container entrypoint with migration and seed checks
├── requirements.txt          # Root Python dependencies
├── pytest.ini               # Pytest configuration
└── PROGRESS.md               # Strict 18-phase memory and audit tracker
```

---

## 7. Installation & Setup

### Option A: Running via Docker Compose (Recommended)
Ensure Docker and Docker Compose are installed:
```bash
# 1. Clone the repository
git clone https://github.com/username/Janadhwani.git
cd Janadhwani

# 2. Build and launch all 3 containers (Database, Backend, Frontend)
docker-compose up --build -d

# 3. Access the applications
# Citizen Portal:          http://localhost/
# Admin Command Center:    http://localhost/admin
# Backend Swagger Docs:    http://localhost:8000/api/docs
```

### Option B: Local Development Setup

#### 1. Backend Setup
```bash
# Create and activate Python virtual environment
python -m venv .venv
# On Windows:
.venv\Scripts\activate
# On Linux/macOS:
# source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run database migrations and seeds
python -m alembic upgrade head
python -c "from backend.app.db.session import SyncSessionLocal; from backend.app.db.seed import seed_database; seed_database(SyncSessionLocal())"

# Start the FastAPI backend server
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```

#### 2. Frontend Setup
```bash
cd frontend

# Install Node dependencies
npm install

# Start Vite development server
npm run dev
# The frontend will run at http://localhost:3000
```

---

## 8. Running the Automated Test Suites

### Backend Tests & Coverage
```bash
# Run all 71 backend tests
pytest -v

# Run with full statement coverage report
pytest --cov=backend/app --cov-report=term-missing
```

### Frontend Tests & Type Checking
```bash
cd frontend

# Run all 21 Vitest unit & integration tests
npm test

# Run TypeScript type check and production bundle compilation
npm run build
```

---

## 9. Academic Project Metadata

- **Project Title**: JANADHWANI (ಜನಧ್ವನಿ) — An AI-Powered Kannada Public Grievance Intelligence and Management System
- **Degree**: Bachelor of Engineering (B.E.) in Computer Science and Engineering
- **Academic Year**: 2025 – 2026
- **Affiliation**: Visvesvaraya Technological University (VTU), Belagavi, Karnataka
- **Primary Domain**: Natural Language Processing (NLP), Multilingual Artificial Intelligence, Full-Stack Civic Governance Systems

---

## 10. License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
