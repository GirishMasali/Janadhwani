# JANADHWANI — Phase 0 UI Redesign & Architecture Audit

**Audit Date:** 2026-12-12  
**Repository:** `d:\Janadhwani`  
**Scope:** Full read-only inspection of Frontend (`frontend/src`), Backend (`backend/app`), Database (`janadhwani_dev.db` & `backend/alembic`), ML/NLP (`ml/` & `backend/app/nlp`), and Test Suites.

---

## 1. Existing Technology Stack & Verified State

- **Frontend:** React `18.3.1`, Vite `5.4.2`, TypeScript `5.5.3`, `react-router-dom` `6.26.2`, `lucide-react` `0.441.0`, Vitest `2.0.5`, `@testing-library/react` `16.0.0`.
- **Backend:** FastAPI (`backend/app/main.py`), Pydantic v2 (`backend/app/schemas/`), SQLAlchemy 2.0 async (`sqlite+aiosqlite:///./janadhwani_dev.db` in dev; PostgreSQL configured in `.env.example` / `backend/app/core/config.py`), Alembic (`backend/alembic/versions/2026_11_22_1818-1432dd075506_initial_schema_all_entities.py`), `bcrypt` (`backend/app/core/security.py`).
- **AI / NLP Services:**
  - Kannada preprocessing & normalization: `backend/app/nlp/preprocessing/` (`normalize.py`, `pipeline.py`, `stopwords.py`, `tokenizer.py`, `location_extractor.py`).
  - Multi-task classification (Department, Category, Urgency): `ml/inference/predictor.py` (SVM/NB `.joblib` models) and `ml/inference/transformer_predictor.py` (IndicBERT).
  - Semantic duplicate detection & clustering: `backend/app/nlp/duplicate_detection/` (`embedder.py`, `matcher.py`, `clustering.py`, `service.py`).
  - Bilingual summarization: `backend/app/nlp/summarization/` (`kannada_extractive.py`, `english_structured.py`, `service.py`).
  - Kannada Speech-to-Text: `backend/app/services/speech_service.py` & `backend/app/api/v1/endpoints/speech.py`.
- **Database State (`janadhwani_dev.db`):**
  - 12 tables: `alembic_version`, `departments`, `locations`, `users`, `categories`, `complaints`, `complaint_clusters`, `complaint_embeddings`, `complaint_predictions`, `complaint_status_history`, `duplicate_relations`, `summaries`.
  - **27 existing complaints** (`19` with status `'submitted'`, `8` with status `'resolved'`).
  - **1 seeded user:** `id=1, username='admin', role='admin', is_active=1`.
- **Baseline Test Suite:**
  - Frontend: `vitest run` — **4 test files, 27 passed (27)**.

---

## 2. Folder, Route & Component Inventory

### 2.1 Frontend Routes (`frontend/src/App.tsx`)
| Route | Page Component | Wrapper / Guard | Current State |
| :--- | :--- | :--- | :--- |
| `/` | `LandingPage.tsx` | `CitizenLayout` | 2-card role selector (Citizen vs Govt Officer). Missing full public service portal sections. |
| `/submit` | `SubmitComplaintPage.tsx` | `CitizenLayout` | Single-page form with voice input, hardcoded `WARDS` list, client-side regex/fallback AI preview. |
| `/track` | `TrackComplaintPage.tsx` | `CitizenLayout` | Search by ID + 3-step horizontal stepper (`Registered`, `Under Review`, `Resolved`). |
| `/login` | `OfficerLoginPage.tsx` | None | Hardcoded `admin`/`admin123` check in frontend; displays default credentials on screen. |
| `/admin` | `AdminDashboardPage.tsx` | `OfficerProtectedRoute` | 4 tabs (`overview`, `complaints`, `clusters`, `locations`). Guarded only by `sessionStorage`. |
| `*` | Redirect to `/` | — | Catch-all fallback. |

### 2.2 Reusable Components (`frontend/src/components/`)
- **Shared / Citizen:**
  - `Header.tsx`: Brand seal (`ಜನ`), title/tagline, language toggle (`kn`/`en`), 4 nav links (`Home`, `Submit Grievance`, `Track Grievance`, `Ward Office`).
  - `Footer.tsx`: 3-column footer with helplines (`BBMP: 1533`, `BESCOM: 1912`, `BWSSB: 1916`, `Emergency: 112`) and academic badge.
  - `VoiceRecorder.tsx`: Kannada Web Speech API / audio upload recorder.
  - `AIPreviewCard.tsx`: Displays predicted department, category, `UrgencyBadge`, duplicate alert, and summary.
  - `UrgencyBadge.tsx`: Color-coded urgency pill (`low`, `medium`, `high`, `critical`).
  - `OfficerProtectedRoute.tsx`: Client-only `sessionStorage` check.
- **Admin (`frontend/src/components/admin/`):**
  - `AdminHeader.tsx`: Admin title, link to `/`, language toggle, static `Ward Nodal Officer` pill, logout button.
  - `KPICards.tsx`: Top-level summary cards.
  - `DepartmentBarChart.tsx` & `UrgencyDonutChart.tsx`: Chart visualizations.
  - `ComplaintsTable.tsx`: Search, department/urgency/status/date filters, quick status dropdown, inspect button.
  - `ComplaintDetailModal.tsx`: Modal showing original Kannada text, summaries, AI classifications, status update & notes.
  - `DuplicateClustersView.tsx`: Cluster grid; currently uses `window.alert()` on batch action button.
  - `LocationHotspotsView.tsx`: Ward hotspot cards; falls back to hardcoded sample hotspots when empty.

### 2.3 Backend API Endpoints (`backend/app/api/v1/endpoints/`)
- **Complaints (`/api/complaints`):**
  - `POST /api/complaints` — Create complaint & run `ai_pipeline.analyze_complaint`.
  - `GET /api/complaints` — Paginated list with filters (`department_id`, `category_id`, `urgency`, `status`, `area`, `search`, `date`).
  - `GET /api/complaints/{complaint_id}` — Detailed complaint + status history.
  - `PATCH /api/complaints/{complaint_id}/status` — Update status & write `ComplaintStatusHistory`.
  - `GET /api/complaints/{complaint_id}/analysis` — Retrieve AI predictions, duplicate info, and summaries.
- **Dashboard (`/api/dashboard`):**
  - `GET /summary`, `/departments`, `/categories`, `/urgency`, `/trends`, `/locations`, `/duplicates`.
- **Locations (`/api/locations`):**
  - `GET /hotspots`, `/geojson`, `/wards`, `POST /extract`.
- **Speech (`/api/speech`):**
  - `POST /transcribe`.

---

## 3. Identified Gaps & Redesign Requirements

### A. Security & Authentication Gaps
1. **No Backend Auth Endpoints:** `User` model and `bcrypt` helpers (`get_password_hash`, `verify_password`) exist, and `config.py` defines `JWT_ALGORITHM` and `ACCESS_TOKEN_EXPIRE_MINUTES`, but no `/api/auth/*` router exists.
2. **Frontend-Only Officer Auth:** `OfficerLoginPage.tsx` hardcodes `admin` / `admin123` in TypeScript and exposes `.credentials-hint-box` publicly on the login screen. `OfficerProtectedRoute.tsx` only checks `sessionStorage`.
3. **Unprotected Officer/Write Endpoints:** `PATCH /api/complaints/{id}/status` and `/api/dashboard/*` have no role-based token dependency (`Depends(get_current_officer)`).
4. **Missing Citizen Auth:** No Citizen Registration, Login, Logout, Citizen Dashboard, or "My Grievances" scoped to authenticated citizens.

### B. UI / Design System Gaps
1. **Color & Visual Identity:** Current `index.css` (`2770+` lines) uses `#0f2b5c`, `#d97706`, `#f8fafc`, heavy gradients, and inline `style={{...}}` blocks in `ComplaintsTable.tsx` and `ComplaintDetailModal.tsx`. Target palette requires `#102B55`, `#183B70`, `#E69A25`, `#F4F7FB`, `#182B45`, `#16865B`, `#E59A23`, `#D94B4B` following the 60-30-10 rule.
2. **Feedback & Interaction Patterns:** `DuplicateClustersView.tsx` uses `alert(...)`. Missing reusable `NotificationToast`, `ConfirmationDialog`, `LoadingSkeleton`, `EmptyState`, and React `ErrorBoundary`.
3. **Excessive Emoji & Academic Badge:** Footer displays `Final-Year B.E. CSE Project (2026)` and headers/cards use decorative emojis that should be replaced with clean `lucide-react` government-grade icons.

### C. Citizen Portal Gaps
1. **Public Landing Page:** Missing hero (`Your Voice. Your Ward. Your Solution.`), service workflow steps, 7 key service categories, transparency/lifecycle explanation, and full accessible footer links (About, Help & Support, Privacy Policy, Accessibility, Contact).
2. **Submit Grievance:** Uses hardcoded `WARDS` array instead of `/api/locations/wards`; uses client-side heuristic `createClientFallbackAnalysis` instead of a real backend AI preview endpoint; lacks step-by-step guided flow with confirmation summary before final submit, audio playback/clear controls, and optional supporting evidence upload.
3. **Track Grievance:** Uses a 3-step horizontal bar instead of an event-driven vertical timeline (up to 8 stages, rendering only events that actually occurred). Lacks post-resolution citizen feedback & satisfaction rating persisted to the backend.
4. **Citizen Dashboard & My Grievances:** Not yet implemented.

### D. Ward Nodal Officer Portal Gaps
1. **Mock Data Fallbacks:** `adminApi.ts` returns hardcoded mock numbers (`142`, `9`, etc.) on error, `DashboardService.get_summary` sets `data_label="Demo/Sample Data."`, and `LocationHotspotsView.tsx` renders 4 hardcoded sample wards if `hotspots` is empty. Must show genuine DB data and proper empty states instead.
2. **Case Management Workspace:** `ComplaintsTable.tsx` lacks Category column, Ward filter, Pagination controls, and column sorting.
3. **Missing Officer Views:** Dedicated **Escalation Management** page/tab, **Reports & Analytics** page/tab (with backend CSV/JSON export), cluster drill-down (inspecting individual complaints in a cluster), and real audit-logged actions (Acknowledge, Update Status, Remarks, Escalate, Resolve, Evidence Upload).

### E. Status Model Compatibility
- Existing DB records use `'submitted'` (`19` rows) and `'resolved'` (`8` rows); schema also allows `'registered'`, `'in_progress'`, `'rejected'`.
- All new transitions, timeline events, and filters must preserve backward compatibility with `'submitted'` as initial registration status alongside `'in_progress'`, `'resolved'`, `'rejected'`, and any new statuses (e.g., `'acknowledged'`, `'escalated'`, `'closed'`) must be supported cleanly without breaking historical rows.

---

## 4. Phased Implementation Plan
- **Phase 1:** Design System (`index.css` CSS custom properties for 60-30-10 palette, typography, spacing, reusable UI primitives).
- **Phase 2:** Shared Application Shell (GovernmentHeader, CitizenNavbar, Footer, Toast/Dialog/Skeleton/EmptyState/ErrorBoundary, centralized `en.ts`/`kn.ts` i18n keys).
- **Phase 3:** Citizen Experience (Public Landing Page, Citizen Auth, Citizen Dashboard, Guided Submit Grievance + real AI preview, Event-driven Vertical Tracking Timeline, My Grievances, Feedback & Rating).
- **Phase 4:** Ward Nodal Officer Experience (Secure Login without exposed default credentials, Overview Dashboard, Grievance Management with filters/pagination/sorting/drawer, Recurring Clusters drill-down, Ward Hotspots, Escalation Management, Reports & Analytics).
- **Phase 5:** Backend API & Workflow Integration (Alembic migrations for new tables/fields like `feedback`, `escalations`, `citizen_id`, `evidence`; `/api/auth/*` JWT auth; `/api/complaints/preview` AI preview; audit-logged transitions).
- **Phase 6:** Responsiveness & WCAG 2.2 AA Accessibility pass.
- **Phase 7:** Full Testing, Browser Console & Responsive Verification, Final Deliverables (`PROGRESS.md`, Testing/Remaining Issues/Deployment Readiness Reports).
