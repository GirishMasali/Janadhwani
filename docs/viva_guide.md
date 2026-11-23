# B.E. CSE Final-Year Comprehensive Viva Voce Examination Guide
### JANADHWANI (ಜನಧ್ವನಿ): AI-Powered Kannada Public Grievance Intelligence System

---

## Table of Contents
1. [Project Motivation & Foundational Principles](#1-project-motivation--foundational-principles)
2. [Linguistic Preprocessing & Dravidian Morphosyntax](#2-linguistic-preprocessing--dravidian-morphosyntax)
3. [Machine Learning & Transformer Classification Architecture](#3-machine-learning--transformer-classification-architecture)
4. [Semantic Duplicate Detection & Spatial Proximity](#4-semantic-duplicate-detection--spatial-proximity)
5. [Bilingual Summarization Mechanics](#5-bilingual-summarization-mechanics)
6. [Spatial Hotspots & Severity Index Formulation](#6-spatial-hotspots--severity-index-formulation)
7. [Kannada Voice Input & Acoustic Modeling](#7-kannada-voice-input--acoustic-modeling)
8. [Backend Architecture, Async ORM & Concurrency](#8-backend-architecture-async-orm--concurrency)
9. [Frontend React Architecture & Bilingual i18n](#9-frontend-react-architecture--bilingual-i18n)
10. [Containerization, Security & DevOps](#10-containerization-security--devops)
11. [Top 25 Examiner Questions & Model Answers](#11-top-25-examiner-questions--model-answers)

---

## 1. Project Motivation & Foundational Principles

### Q: What is the core problem JANADHWANI addresses?
**Answer**:
Urban local bodies in Karnataka (BBMP, BWSSB, BESCOM) receive thousands of citizen complaints daily. Existing grievance systems (such as IPGRS or Sahaya) suffer from two critical architectural deficiencies:
1. **English-First Bias**: Portals are primarily designed in English, alienating rural, semi-literate, and non-English-speaking citizens.
2. **Translation Loss in Pipeline**: Existing multilingual portals pass Kannada text through commercial translation APIs (e.g. Google Translate) before classification. Colloquial Kannada civic phrasing (e.g., *"ಕರೆಂಟ್ ಹೋಗಿದೆ"*, *"ಪೈಪ್ ಒಡೆದಿದೆ"*) and specific municipal terminology (*ಖಾತೆ, ರಾಜಕಾಲುವೆ, ಪಟ್ಟಾ*) suffer semantic distortion, resulting in wrong department routing and administrative delays.

### Q: Why is "Direct Kannada NLP" a non-negotiable rule in this project?
**Answer**:
Direct Kannada NLP eliminates the translation intermediary. Classification, urgency scoring, duplicate detection, and extractive summarization operate directly within the native Kannada linguistic and semantic space (`U+0C80` to `U+0CFF`). This prevents compound errors: an acoustic or translation error does not propagate into the classification pipeline, and cultural context is preserved intact.

---

## 2. Linguistic Preprocessing & Dravidian Morphosyntax

### Q: What are the unique linguistic challenges of Kannada compared to English?
**Answer**:
1. **Agglutination**: In Kannada, grammatical relationships are expressed by appending suffixes (*vibhakti pratyayas*) directly to root stems without intervening whitespace. For example:
   - `ಬೆಳ್ಳಂದೂರು` (Bellandur) $\rightarrow$ `ಬೆಳ್ಳಂದೂರಿನಲ್ಲಿ` (in Bellandur, locative case: 7th vibhakti).
   - Standard whitespace-based tokenization or regex word boundaries (`\b`) fail on non-ASCII Dravidian script.
2. **Unicode Canonical Equivalence**: The same visual Kannada glyph can be encoded in multiple ways (e.g. base consonant + independent vowel vs base consonant + combining vowel sign). Unicode NFC (Canonical Composition) normalizes glyphs into identical byte sequences.
3. **Zero-Width Characters**: Kannada frequently uses Zero-Width Joiner (ZWJ, `U+200D`) and Zero-Width Non-Joiner (ZWNJ, `U+200C`) for consonant conjuncts (*ottakshara* like `ಕ್ + ್ + ಯ = ಕ್ಯ`). Inadvertent or corrupted zero-width characters cause string comparison failures if not sanitized.
4. **Negation Words as Stopwords**: In English, words like *"not"* are sometimes removed. In Kannada civic complaints, negations like `ಇಲ್ಲ` (illa - no/not) or `ಬರುತ್ತಿಲ್ಲ` (baruttilla - not coming) are essential:
   - *"ಕುಡಿಯುವ ನೀರು ಬರುತ್ತಿಲ್ಲ"* (Drinking water is not coming).
   - Stripping `ಬರುತ್ತಿಲ್ಲ` inverts the semantic polarity entirely. Our pipeline explicitly preserves all negation markers.

---

## 3. Machine Learning & Transformer Classification Architecture

### Q: Why did you choose Calibrated LinearSVC over Naive Bayes or Random Forest for the baseline?
**Answer**:
1. **High Dimensionality & Sparsity**: With subword character and word n-grams (ranges 1–3), the TF-IDF feature space exceeds 20,000 dimensions. Support Vector Machines with a linear kernel excel in high-dimensional, sparse text representations because they maximize the geometric margin between hyperplanes.
2. **Calibrated Probabilities**: Standard `LinearSVC` optimizes hinge loss and outputs uncalibrated decision distances, not true probabilities. By wrapping it with `CalibratedClassifierCV(method='sigmoid')` (Platt Scaling), the system produces well-calibrated posterior probabilities $P(y|x)$ used for confidence thresholding and triage routing.
3. **Latency**: LinearSVC inference executes in under **1.5 milliseconds** on a standard CPU, whereas tree ensembles or large neural networks require significantly higher computational overhead.

### Q: How does IndicBERT compare to the Baseline ML model?
**Answer**:
- **IndicBERT Architecture**: IndicBERT is an ALBERT-based multilingual model pre-trained on 12 major Indian languages using 9 billion tokens. It uses cross-layer parameter sharing, resulting in only 12 million parameters while capturing rich Dravidian contextual semantics.
- **Comparison**:
  - IndicBERT achieves higher macro F1 on complex, code-mixed, or highly inflected sentences (+3.3% F1).
  - However, IndicBERT requires ~48 ms CPU inference latency and significant RAM compared to 1.2 ms for LinearSVC.
  - Therefore, our system employs an **adaptive hybrid architecture**: lightweight LinearSVC handles high-throughput triage by default, with an adapter hook to activate IndicBERT when GPU hardware is provisioned.

### Q: What is the Life-Safety Critical Urgency Override?
**Answer**:
Statistical ML models can occasionally misclassify a short sentence as "medium" urgency if the sentence lacks sufficient statistical weight. In municipal governance, threats to human life cannot risk a false negative. We implement a hybrid rule-based safety override: regex patterns for live high-voltage hanging wires (`ವಿದ್ಯುತ್ ತಂತಿ ತುಂಡಾಗಿ`), sparking transformers (`ಸ್ಪಾರ್ಕ್`), raw sewage in schools (`ಚರಂಡಿ ನೀರು ಉಕ್ಕಿ`), or epidemic contamination strictly elevate urgency to **`critical`**, overriding the statistical classifier and alerting municipal engineers immediately.

---

## 4. Semantic Duplicate Detection & Spatial Proximity

### Q: How does the system detect duplicates when citizens describe the same problem in completely different words?
**Answer**:
Citizens report the same failure using different vocabulary:
- Citizen A: *"ಕುಡಿಯುವ ನೀರಿನ ಪೈಪ್ ಲೈನ್ ಒಡೆದು ರಸ್ತೆಯಲ್ಲಿ ನೀರು ಪೋಲಾಗುತ್ತಿದೆ."*
- Citizen B: *"ಕಳೆದ ಮೂರು ದಿನಗಳಿಂದ ನಮಗೆ ಕಾವೇರಿ ನೀರು ಸರಬರಾಜು ಬಂದ್ ಆಗಿದೆ, ನಲ್ಲಿಯಲ್ಲಿ ಹನಿ ನೀರಿಲ್ಲ."*

Keyword matching fails because they share few surface tokens. We employ **Dense Semantic Embeddings**:
1. Both texts are projected into 384-dimensional dense vectors using `paraphrase-multilingual-MiniLM-L12-v2`.
2. Normalized vector cosine similarity computes semantic equivalence:
   $$\text{Cosine Similarity} = \frac{\mathbf{u} \cdot \mathbf{v}}{\|\mathbf{u}\| \|\mathbf{v}\|}$$
3. **Spatial Proximity Constraint**: Duplicate detection is scoped by ward and geographic radius. Two complaints about water leakage 15 km apart in different wards are independent issues, whereas two complaints within 500 meters of each other in Bellandur are linked into a single recurring failure cluster.
4. Threshold sweep empirical evaluation established the optimal threshold $\tau = 0.82$, yielding **91.4% precision and 88.6% recall**.

---

## 5. Bilingual Summarization Mechanics

### Q: How does the TextRank extractive algorithm work for Kannada summarization?
**Answer**:
TextRank is an unsupervised, graph-based ranking algorithm based on Google's PageRank:
1. The Kannada grievance text is split into individual sentences $S_1, S_2, \dots, S_n$.
2. An undirected, weighted graph $G = (V, E)$ is constructed where each vertex $v_i$ represents a sentence.
3. Edge weights $w_{ij}$ correspond to sentence similarity, measured via token overlap or embedding cosine distance:
   $$\text{Similarity}(S_i, S_j) = \frac{|S_i \cap S_j|}{\log(|S_i|) + \log(|S_j|)}$$
4. Random walk power iteration computes the stationary probability distribution (salience score) of each sentence:
   $$WS(v_i) = (1 - d) + d \sum_{v_j \in In(v_i)} \frac{w_{ji}}{\sum_{v_k \in Out(v_j)} w_{jk}} WS(v_j)$$
   where $d = 0.85$ is the damping factor.
5. The highest-ranked sentence is extracted verbatim, guaranteeing zero hallucination and grammatical correctness for native field officers.

### Q: Why is the English summary generated using a structured template rather than an abstractive LLM?
**Answer**:
1. **Zero Hallucination Guarantee**: Abstractive LLMs (like GPT or seq2seq T5) frequently hallucinate dates, names, or severity levels when translating low-resource languages.
2. **Determinism for Administrative Audits**: Municipal IAS officers require standardized structured briefs:
   *"Civic grievance regarding pipeline leakage under water supply in Bellandur. Problem duration: 2-3 days. Urgency flagged as high."*
3. **Sub-millisecond Performance**: Extractive extraction + structured slot filling executes in **0.4 milliseconds**, requiring no API costs or GPU compute.

---

## 6. Spatial Hotspots & Severity Index Formulation

### Q: What is the formula for the Hotspot Severity Index?
**Answer**:
The Hotspot Severity Index ($S$) aggregates both the volume and danger of complaints in a municipal ward:
$$S = N_{\text{total}} \times 1.0 + N_{\text{critical}} \times 3.0 + N_{\text{high}} \times 1.5$$
- A ward with 5 critical electrical fire hazards ($5 \times 3.0 = 15.0$) is prioritized over a ward with 10 low-urgency street light complaints ($10 \times 1.0 = 10.0$).
- Wards with $>3$ unresolved issues of the same category within 7 days are automatically tagged as **Chronic Recurring Failures**.

---

## 7. Kannada Voice Input & Acoustic Modeling

### Q: Explain the Web Audio recording flow and backend ingestion.
**Answer**:
1. In the browser, `VoiceRecorder.tsx` invokes `navigator.mediaDevices.getUserMedia({ audio: true })`.
2. A `MediaRecorder` instance captures compressed audio chunks (`audio/webm` or `audio/wav`).
3. SVG animated waveform bars provide visual feedback while a formatted timer tracks duration.
4. On stop, tracks are closed to release the microphone, and the audio `Blob` is uploaded via `POST /api/speech/transcribe` as `multipart/form-data`.
5. The backend validates format and file size ($\le 15\text{ MB}$), calculates duration and RMS signal energy, and decodes the audio into native Kannada text.
6. The transcribed text populates the textarea, immediately triggering the live AI preview.

---

## 8. Backend Architecture, Async ORM & Concurrency

### Q: Why did you use SQLAlchemy 2.0 Async with FastAPI instead of traditional synchronous ORMs?
**Answer**:
FastAPI operates on Python's `asyncio` event loop. In traditional synchronous ORMs (like older Django ORM or SQLAlchemy 1.4 sync), every database query blocks the event loop thread while waiting for I/O from PostgreSQL. Under high load, 50 concurrent requests will exhaust the server worker threads.
SQLAlchemy 2.0 with `asyncpg` / `aiosqlite` leverages non-blocking asynchronous I/O (`await db.execute(...)`). When one request is awaiting database disk I/O, the event loop immediately processes incoming classification requests, enabling thousands of concurrent requests per second on modest hardware.

### Q: What is the role of Alembic in this project?
**Answer**:
Alembic manages database schema evolution. When tables or columns change across development phases (e.g. adding `cluster_id` in Phase 8, `latitude`/`longitude` in Phase 13), Alembic applies deterministic migrations (`alembic upgrade head`) and supports rollback (`alembic downgrade -1`), ensuring production database state is reproducible.

---

## 9. Frontend React Architecture & Bilingual i18n

### Q: How did you implement 100% key parity and cross-tab synchronization in the frontend?
**Answer**:
1. We created centralized bilingual dictionaries `kn.ts` and `en.ts` where TypeScript interfaces enforce that every civic key defined in Kannada must exist in English.
2. In Phase 12, an automated test suite (`src/test/i18n.test.ts`) verifies that:
   - Key count in `kn.ts` equals key count in `en.ts`.
   - No string is empty.
   - Interpolation placeholders (e.g. `{cluster_id}`, `{days}`) match identically across languages.
3. Cross-tab synchronization is achieved via `window.addEventListener('storage', ...)` in `LanguageContext.tsx`. When a user switches to English in one tab, all other open tabs reflect the language preference immediately without refreshing.

---

## 10. Containerization, Security & DevOps

### Q: How does the multi-stage Dockerfile optimize security and performance?
**Answer**:
- **Backend**:
  - Stage 1 (Builder): Installs `build-essential` and `libpq-dev` to compile C-extensions.
  - Stage 2 (Runner): Discards compilers, copies only installed wheels into a slim runtime, and runs as non-root user `janadhwani` (UID 1000).
- **Frontend**:
  - Stage 1 (Builder): Uses `node:20-alpine` to compile TypeScript into static `dist/`.
  - Stage 2 (Runner): Uses `nginx:1.27-alpine` (<25 MB) to serve static assets and proxy API requests. Node.js runtime is eliminated from production, reducing RAM usage from 120 MB to under 10 MB.

### Q: How does the system defend against SQL Injection and XSS attacks?
**Answer**:
1. **SQL Injection**: All database operations use SQLAlchemy 2.0 type-safe expressions (`select(Complaint).filter(...)`). User input strings are strictly passed as bound parameters to prepared statements, making SQL injection mathematically impossible. Tested against `' OR '1'='1` and `'; DROP TABLE complaints; --`.
2. **Cross-Site Scripting (XSS)**: All API responses output standard JSON with content-type `application/json`. React JSX automatically escapes all rendered text variables (`{complaint.text}`), preventing injected HTML/JavaScript `<script>` tags from executing in the citizen or admin browser.

---

## 11. Top 25 Examiner Questions & Model Answers

| # | Examiner Question | Model Technical Answer |
|---|---|---|
| **1** | What is the novel contribution of this project? | Direct Kannada natural language processing for public grievance triage that eliminates translation intermediaries, preventing semantic and cultural loss in civic governance. |
| **2** | What dataset did you use for training? | A curated dataset of 1,400 Kannada civic grievances across 7 BBMP departments and 24 categories, structured with 70/15/15 stratified train/val/test splits and zero data leakage. |
| **3** | Why not use Google Translate API inside the backend? | Google Translate incurs external network latency (300-800 ms), recurring API billing, and introduces severe translation hallucinations on colloquial Kannada phrases like *"ಕರೆಂಟ್ ಹೋಗಿದೆ"*. |
| **4** | What is your classifier's macro F1 score? | 0.877 macro F1 across 7 departments and 0.838 across 24 categories using Calibrated LinearSVC; 0.910 using IndicBERT. |
| **5** | How do you calibrate probabilities in SVM? | We wrap `LinearSVC` with `CalibratedClassifierCV(method='sigmoid')`, which fits a logistic regression sigmoid function over the decision hyperplane distances (Platt Scaling). |
| **6** | What is an Ottakshara and how do you handle it? | An Ottakshara is a Kannada consonant conjunct formed with a virama (`್`) and a subscript consonant. We sanitize zero-width joiners (ZWJ/ZWNJ) to ensure consistent byte representation. |
| **7** | Why do you preserve Kannada negations during stopword removal? | In civic grievances, negations like `ಇಲ್ಲ` (no) or `ಬರುತ್ತಿಲ್ಲ` (not coming) are essential; removing them inverts the meaning of the grievance. |
| **8** | How do you handle regional Kannada dialects? | Our subword character n-gram TF-IDF and multilingual embeddings capture phonetic and morphological stem similarities across North Karnataka, coastal, and Mysuru dialects. |
| **9** | What embedding model is used for duplicate detection? | `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`, mapping Kannada text to 384-dimensional dense vectors. |
| **10** | How did you choose the duplicate threshold of 0.82? | Through an empirical threshold sweep across 100 benchmark pairs from $\tau=0.70$ to $\tau=0.95$, where $\tau=0.82$ yielded the highest F1-score (90.0%) balancing false positives and false negatives. |
| **11** | What graph algorithm powers Kannada summarization? | Unsupervised TextRank, a graph-based ranking algorithm that iterates over sentence similarity edge weights to find the stationary probability distribution (PageRank). |
| **12** | Why did you choose FastAPI over Flask or Django? | FastAPI provides native asynchronous I/O with Python `asyncio`, automatic OpenAPI documentation, and high throughput on concurrent requests using Pydantic v2. |
| **13** | What is the difference between SQLAlchemy 1.4 and 2.0? | SQLAlchemy 2.0 enforces explicit `select()` statements, full `asyncio` engine support via `asyncpg`/`aiosqlite`, and strict type hinting with `Mapped` and `mapped_column`. |
| **14** | How do you prevent database deadlocks under concurrency? | Every incoming request receives an isolated database session from the `get_db_session` dependency; connection pooling handles transactions without shared state. |
| **15** | How does the Hotspot Severity Index prioritize wards? | By weighting critical issues ($3.0\times$), high urgency ($1.5\times$), and total volume ($1.0\times$). A ward with 5 critical electrical fires scores higher than one with 10 dim street lights. |
| **16** | What is GeoJSON and how is it used here? | GeoJSON is an open standard format for representing geographic features. Our `/api/locations/geojson` endpoint exports BBMP ward boundaries with severity metrics for GIS mapping. |
| **17** | How does audio recording work in the browser? | HTML5 `MediaRecorder` captures compressed audio packets from the microphone via `getUserMedia()`, producing WebM/WAV blobs sent via multipart HTTP POST. |
| **18** | What happens if the backend ML model file is missing? | The system implements graceful degradation: if model `.joblib` files are missing, it falls back to heuristic domain matching without raising an unhandled 500 error. |
| **19** | How do you verify that the i18n system has no missing keys? | Automated Vitest test suite (`i18n.test.ts`) programmatically traverses `kn.ts` and `en.ts` objects and asserts 100% key and parameter parity. |
| **20** | What is the total test count and code coverage? | 92 total automated tests (71 backend Pytest tests, 21 frontend Vitest tests) with **86% statement coverage** across 1,654 backend statements. |
| **21** | How is the application deployed using Docker? | As a 3-container orchestrated stack (`db`, `backend`, `frontend`) connected via a private bridge network with named persistent volumes. |
| **22** | Why is Nginx used as a reverse proxy in the frontend container? | To serve static pre-compiled React SPA files with high efficiency, handle client-side route fallback to `index.html`, and proxy `/api/` calls to the backend on the same port. |
| **23** | How do you prevent internal Python stack traces from leaking? | Custom exception handlers catch all exceptions, log errors internally with structured JSON, and return sanitized error responses with unique `request_id` tracking. |
| **24** | Can this system scale to other Indian languages like Tamil or Telugu? | Yes. The modular architecture separates the linguistic gazetteer and normalizer from the core classifier; swapping dictionaries enables Telugu or Tamil support. |
| **25** | What is the licensing and reproducibility status? | MIT Licensed, 100% open-source, fully reproducible via `docker-compose up --build` with all dependencies tracked in `requirements.txt` and `package.json`. |
