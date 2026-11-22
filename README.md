# JANADHWANI (ಜನಧ್ವನಿ)
### An AI-Powered Kannada Public Grievance Intelligence and Management System

JANADHWANI is a final-year B.E. Computer Science and Engineering project designed to streamline, categorize, and prioritize public grievances submitted in the Kannada language. It provides a native Kannada-first interface for citizens and a comprehensive bilingual intelligence dashboard for municipal administrators.

---

## 1. Project Highlights
- **Direct Kannada NLP**: Grievances are analyzed directly in Kannada without intermediate translation.
- **Multitask Classification**: Automated prediction of civic department (7 classes), specific issue category, and urgency level.
- **Semantic Duplicate Detection**: Multilingual Sentence Transformer embeddings with cosine similarity to identify and link duplicate complaints across an area.
- **Extractive Bilingual Summaries**: Compact English and Kannada summaries preserving critical entities (location, duration, severity).
- **Bilingual Administration**: Admin dashboard offering seamless switching between English and Kannada (`English | ಕನ್ನಡ`).

---

## 2. Technology Stack
- **Frontend**: React + Vite + TypeScript, React Router, Recharts, i18next
- **Backend**: Python 3.10+, FastAPI, Pydantic v2
- **Database**: PostgreSQL, SQLAlchemy 2.0, Alembic
- **NLP / ML**: scikit-learn (TF-IDF + SVM baseline), Sentence Transformers, IndicBERT
- **Speech**: Kannada Speech-to-Text layer with manual fallback
- **DevOps**: Docker, Docker Compose, Git

---

## 3. Project Documentation & Tracking
- **System Architecture**: [docs/architecture.md](docs/architecture.md)
- **Phase-by-Phase Progress**: [PROGRESS.md](PROGRESS.md)
- **Environment Template**: [.env.example](.env.example)

---

## 4. Current Status
The project follows a strict 18-phase build and verification methodology.
Currently completed: **Phase 1 (Repository inspection and architecture)**.
Refer to [PROGRESS.md](PROGRESS.md) for current phase gates and evaluation logs.
