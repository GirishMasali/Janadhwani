# Final-Year Project Demonstration & Presentation Script
### JANADHWANI (ಜನಧ್ವನಿ): AI-Powered Kannada Public Grievance Intelligence System
**Target Presentation Time**: 7 to 10 Minutes  
**Target Audience**: External Examiners, Project Evaluators, Department Faculty

---

## Preparation Checklist Before Starting Demo
1. Start backend server:
   ```bash
   uvicorn backend.app.main:app --port 8000
   ```
2. Start frontend server:
   ```bash
   cd frontend && npm run dev
   ```
3. Open two browser windows:
   - **Citizen Portal**: `http://localhost:3000/` (Kannada-first interface)
   - **Admin Command Console**: `http://localhost:3000/admin` (Bilingual interface)

---

## Act 1: The Problem & Vision (1 Minute)

### Presenter Dialogue:
> *"Respected Examiners and Faculty members, good morning.*  
> *Today, we present **JANADHWANI (ಜನಧ್ವನಿ)** — an AI-Powered Kannada Public Grievance Intelligence and Management System.*  
>
> *In Karnataka, millions of citizens interact daily with urban local bodies like BBMP, BWSSB, and BESCOM. However, nearly all digital grievance portals suffer from a critical barrier: they are **English-first**, or they rely on generic machine translation like Google Translate.*  
>
> *When a citizen speaks or types in native Kannada, generic translation frequently misinterprets colloquial phrasing like 'ಕರೆಂಟ್ ಹೋಗಿದೆ' or municipal terms like 'ಖಾತೆ' and 'ರಾಜಕಾಲುವೆ', leading to bureaucratic misrouting.*  
>
> *Our project establishes a **Direct Kannada NLP Architecture** that classifies, prioritizes, deduplicates, and routes grievances directly in native Kannada script without intermediate translation into English.*  
> *Let us walk you through the live system."*

---

## Act 2: Citizen Voice & Text Grievance Filing (3 Minutes)

### Screen: Citizen Portal (`http://localhost:3000/`)

### Action 1: Demonstrate Kannada-First Brand & Navigation
- Show the top header: Brand name **ಜನಧ್ವನಿ**, tagline *"ಕರ್ನಾಟಕ ಸಾರ್ವಜನಿಕ ಕುಂದುಕೊರತೆ ಬುದ್ಧಿವಂತ ನಿರ್ವಹಣಾ ವ್ಯವಸ್ಥೆ"*.
- Point out that the portal is in native Kannada by default.

### Action 2: Demonstrate Kannada Voice Input (Speech-to-Text)
- Click the **🎙️ ಧ್ವನಿ ಮೂಲಕ ದೂರು ನೀಡಿ (ಮಾತನಾಡಿ)** button.
- Point out the active animated waveform and the recording timer `00:03`.
- Click **⏹️ ಧ್ವನಿ ಮುಕ್ತಾಯಗೊಳಿಸಿ**.
- **Presenter Dialogue**:
  > *"Notice how the spoken audio was captured via the browser's HTML5 MediaRecorder API, streamed to our FastAPI backend, and transcribed directly into native Kannada Unicode text without converting to English phonetics."*
- Show the transcribed Kannada text appearing in the grievance textarea:
  > *"ನಮ್ಮ ಬಡಾವಣೆಯಲ್ಲಿ ಕಳೆದ ನಾಲ್ಕು ದಿನಗಳಿಂದ ಕುಡಿಯುವ ನೀರು ಬರುತ್ತಿಲ್ಲ, ಪೈಪ್ ಒಡೆದು ನೀರು ರಸ್ತೆಯಲ್ಲಿ ಪೋಲಾಗುತ್ತಿದೆ. ದಯವಿಟ್ಟು ಕೂಡಲೇ ಸರಿಪಡಿಸಿ."*

### Action 3: Demonstrate Real-Time AI Intelligence Preview
- Point to the **AI ವಿಶ್ಲೇಷಣಾ ಮುನ್ನೋಟ (AI Intelligence Preview)** card that dynamically appeared below the textarea:
  - **ಗುರುತಿಸಲಾದ ಇಲಾಖೆ (Department)**: `ಜಲಮಂಡಳಿ ಮತ್ತು ಒಳಚರಂಡಿ (Water Supply & Sewerage)`
  - **ಸಮಸ್ಯೆಯ ವರ್ಗ (Category)**: `ಪೈಪ್‌ಲೈನ್ ಸೋರಿಕೆ (Pipeline Leakage)`
  - **ತುರ್ತು ಮಟ್ಟ (Urgency)**: `High` (Highlighted in orange badge with urgency confidence).
- **Presenter Dialogue**:
  > *"As the citizen enters their grievance, our calibrated LinearSVC and linguistic gazetteer analyze the input with sub-second latency, providing immediate feedback before submission."*

### Action 4: Submit Grievance and Show Official Tracking ID
- Select Ward: `ವಾರ್ಡ್ ೧೫೦ - ಬೆಳ್ಳಂದೂರು (Ward 150 - Bellandur)`.
- Enter Area: `5ನೇ ಮುಖ್ಯರಸ್ತೆ (5th Main Road)`.
- Click **ದೂರು ಸಲ್ಲಿಸಿ (Submit Grievance)**.
- Show the **Success Confirmation Card**:
  - Title: *"ದೂರು ಯಶಸ್ವಿಯಾಗಿ ದಾಖಲಾಗಿದೆ!"*
  - Official Tracking ID: `JD-2026-XXXX` (e.g. `JD-2026-4892`).
  - Click **ನಕಲಿಸಿ (Copy ID)** -> Button updates to *"ನಕಲಿಸಲಾಗಿದೆ!"*.

---

## Act 3: Grievance Lifecycle Tracking (1 Minute)

### Screen: Citizen Tracking Page (`http://localhost:3000/track`)

### Action: Look up Tracking ID
- Click **ದೂರು ಸ್ಥಿತಿ ಪರಿಶೀಲಿಸಿ (Track Grievance)** in the top navbar.
- Paste the copied ID `JD-2026-XXXX` into the tracking input and click **ಪರಿಶೀಲಿಸಿ (Track)**.
- Show the 4-step progress stepper:
  1. `ದೂರು ಸ್ವೀಕರಿಸಲಾಗಿದೆ (Registered)` - Complete (Green).
  2. `ಅಧಿಕಾರಿಗೆ ನಿಯೋಜಿಸಲಾಗಿದೆ (Assigned to Officer)`.
  3. `ಪರಿಶೀಲನೆಯಲ್ಲಿದೆ (In Progress)`.
  4. `ಪರಿಹರಿಸಲಾಗಿದೆ (Resolved)`.
- Point out the **Bilingual Summaries**:
  - **ಕನ್ನಡ ಸಾರಾಂಶ (Kannada Summary)**: Extracted verbatim via the unsupervised TextRank graph algorithm.
  - **English Executive Brief**: Standardized structured brief generated for administrative audits.

---

## Act 4: Municipal Admin Intelligence Command Center (3 Minutes)

### Screen: Admin Dashboard (`http://localhost:3000/admin`)

### Action 1: Bilingual Switcher Demonstration
- Point out the top header: Click **English** $\rightarrow$ Whole portal smoothly flips to English.
- Click **ಕನ್ನಡ** $\rightarrow$ Whole portal flips back to Kannada.
- **Presenter Dialogue**:
  > *"Our i18n subsystem guarantees 100% key parity across all 72+ civic keys and synchronizes language state across multiple browser tabs in real-time."*

### Action 2: Executive KPI Cards & Visualizations
- Switch to English for the examiners' review.
- Point out the top 5 metric cards:
  - **Total Grievances Registered**
  - **Pending / Action Required**
  - **In Progress**
  - **Resolved**
  - **Critical Urgency Alert** (Life-Safety Hazards highlighted in red)
- Point out the **Department Distribution Bar Meter**:
  - Shows percentage and count per department (Water Supply, Electricity, Roads, Sanitation).
- Point out the **Urgency Donut Chart**:
  - SVG visual breakdown of Low, Medium, High, and Critical complaints.

### Action 3: Live Grievances Table & Deep-Dive Modal
- Switch to the **Grievances Table** tab.
- Filter by department: Select `Water Supply`.
- Filter by urgency: Select `High`.
- Click **Inspect** on the newly submitted complaint.
- Show the **Complaint Detail Inspection Modal**:
  - Original Kannada text.
  - Predicted department & category with confidence scores.
  - Life-safety urgency badge.
  - Chronological Status History Audit Trail showing the exact timestamp when the AI triage engine routed the grievance.
- Demonstrate status transition:
  - Change status to `In Progress` with comment: *"Junior Engineer assigned to repair pipe."*
  - Click **Update Status** $\rightarrow$ Status history updates instantly.

### Action 4: Recurring Duplicate Clusters Tab
- Click the **Recurring Clusters** tab.
- Show cluster card:
  - Cluster Title: *"Recurring Water Supply Issues in Ward 150 - Bellandur"*.
  - Similar complaints count: e.g. 4 grouped complaints.
  - Highlighting that citizens reporting the same broken main pipe in the same neighborhood are merged automatically using multilingual Sentence-Transformer cosine distance ($\tau=0.82$).

### Action 5: Ward Hotspots Analytics Tab
- Click the **Ward Hotspots** tab.
- Point out the ranked ward distress table:
  - Ward 150 (Bellandur) ranked #1 with **Hotspot Severity Index ($S = 18.5$)**.
  - Highlight the **Chronic Issue Tag** indicating repeated failures.

---

## Act 5: Architecture, Testing, and Conclusion (2 Minutes)

### Presenter Dialogue:
> *"To ensure this platform is production-ready, we implemented a complete software engineering discipline:*
>
> 1. *Across 16 development phases, we wrote a comprehensive automated testing suite with **92 automated tests (71 backend, 21 frontend)**, all 100% passing.*
> 2. *Our backend code coverage achieved **86% statement coverage** across all models, schemas, endpoints, and NLP pipelines.*
> 3. *We evaluated security against SQL injection attacks, Cross-Site Scripting (XSS), and concurrency race conditions, verifying complete parameterization and production error masking.*
> 4. *The entire system is containerized with **Docker and Docker Compose**: a PostgreSQL 16 database with healthchecks, a Python 3.10 slim backend running non-root, and an Nginx alpine reverse proxy serving the React Single Page Application.*
>
> *JANADHWANI bridges the digital divide in Karnataka by providing a truly inclusive, voice-enabled, Kannada-native public grievance platform.*  
> *Thank you. We now welcome questions from the examiners."*

---

## Quick Reference: Anticipated Tough Examiner Questions During Demo

| Question | Quick 1-Sentence Answer |
|---|---|
| *"Can an external citizen submit an image of the pothole?"* | *"Yes, our database schema and API support file attachments via the `attachments` table and S3/MinIO storage hooks."* |
| *"What happens if the citizen speaks mixed Kannada and English?"* | *"Our TF-IDF model uses subword character n-grams and our Sentence-Transformer is multilingual, capturing hybrid code-mixed tokens seamlessly."* |
| *"How do you ensure non-Kannada speakers in Bangalore can use the system?"* | *"The citizen can toggle to English at any time via the one-click header switcher with 100% bilingual translation."* |
| *"Where are the ML model weights stored?"* | *"Model weights are serialized in `ml/models/*.joblib` and loaded once into RAM at server boot time in `main.py` lifespan, ensuring sub-2ms response latency."* |
