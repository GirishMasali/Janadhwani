# JANADHWANI: Admin Intelligence Dashboard

## 1. Executive Summary
The **Janadhwani Municipal Admin Intelligence Dashboard** is an administrative command console built using **React 18, Vite, and TypeScript** that empowers civic officers, nodal engineers, and municipal commissioners to monitor, prioritize, and resolve public grievances across Karnataka.

Integrating directly with the AI classification, duplicate detection, and summarization engines from earlier phases, the admin dashboard provides:
1. **Executive Key Performance Indicators (KPIs)**: Total complaints, under-review counts, resolved counts, critical emergencies, and duplicate cluster rates.
2. **Interactive Visual Analytics**: Department workload distribution bars and urgency donut distributions.
3. **Filterable Grievance Table**: Search and filtering by department, category, urgency tier, status, ward, and keyword with immediate optimistic status updating.
4. **Grievance Deep-Dive Modal**: Side-by-side inspection of original Kannada text, extractive Kannada summary, structured English administrative summary, model confidence scores, and semantic duplicate cluster linkages.
5. **Recurring Civic Issue Clusters**: Grouped municipal problem clusters (`CLUST-{dept}-{ward}-{hash}`) with batch resolution dispatching.
6. **Bilingual Intelligence Switcher**: One-click toggling between `English` and `ಕನ್ನಡ` across all views, controls, and tables.

---

## 2. Dashboard Architecture & Components

```
AdminDashboardPage
├── AdminHeader (Civic emblem, Nodal officer badge, Link to Citizen portal, Bilingual switcher)
├── TabBar (Overview & Analytics | Grievances Table | Recurring Clusters)
│
├── Tab 1: Overview & Analytics
│   ├── KPICards (Total, In-Progress, Resolved, Critical Emergencies, Duplicates)
│   ├── ChartsGrid
│   │   ├── DepartmentBarChart (Horizontal bar distribution with percentage tracks)
│   │   └── UrgencyDonutChart (SVG donut with calculated stroke-dasharray and legend)
│   └── QuickPreviewSection (Recent critical complaints with fast inspect)
│
├── Tab 2: Grievance Management Table
│   ├── TableFiltersBar (Keyword search, Department dropdown, Urgency filter, Status filter)
│   └── ComplaintsTable (Interactive table with inline status dropdown, ward pill, inspect button)
│
├── Tab 3: Recurring Issue Clusters
│   └── DuplicateClustersView (Cluster cards, duplicate rate badge, grouped count, batch resolve)
│
└── ComplaintDetailModal (Deep-dive drawer)
    ├── Original Kannada Grievance Box
    ├── Bilingual Summaries Grid (TextRank Extractive KN + Structured Administrative EN)
    ├── AI Predictions & Confidence Metrics
    ├── Duplicate Cluster Relationship (Similarity score & cluster ID)
    └── Status Transition Controller (Select new status + Resolution notes + Save)
```

---

## 3. Bilingual Intelligence & Language Policy

- **Default Setting**: Persists user choice via `localStorage` (`janadhwani_preferred_lang`), defaulting gracefully to English for administrative tasks while providing instantaneous switching to Kannada.
- **Data Parity**: All department names, urgency levels, status labels, table columns, filter placeholders, and modal sections are mapped in both `i18n/kn.ts` and `i18n/en.ts`.
- **Bilingual Summaries**:
  - **Kannada**: Extractive TextRank summary highlighting key sentences from citizen submissions.
  - **English**: Deterministic structured executive brief with duration, hazard markers, location, and recommended action.

---

## 4. API Integration

The admin dashboard interfaces with the Phase 3 backend endpoints:
- `GET /api/dashboard/summary` $\rightarrow$ KPI summary metrics.
- `GET /api/dashboard/departments` $\rightarrow$ Department volume and percentage breakdown.
- `GET /api/dashboard/urgency` $\rightarrow$ Urgency distribution metrics.
- `GET /api/dashboard/duplicates` $\rightarrow$ Cluster summaries and duplicate rate.
- `GET /api/complaints` $\rightarrow$ Filtered complaints collection.
- `PATCH /api/complaints/{id}/status` $\rightarrow$ Status update with resolution notes.

---

## 5. Verification & Testing

### 5.1 Automated Test Suite (`frontend/src/test/AdminDashboard.test.tsx`)
Vitest test suite validates:
1. `renders admin portal with bilingual header, KPI cards, and tabs`: PASS
2. `toggles bilingual language on admin dashboard`: PASS
3. `switches to complaints tab and filters grievances by search keyword`: PASS
4. `filters complaints by department dropdown`: PASS
5. `opens complaint deep-dive modal and inspects bilingual AI predictions`: PASS
6. `updates complaint status through the action modal`: PASS
7. `switches to recurring problem clusters view and displays semantic clusters`: PASS

### 5.2 Build Status
- `npm run build` compiles `dist/` with 0 type errors in 726ms.
- 14 frontend tests pass across citizen and admin workflows.
