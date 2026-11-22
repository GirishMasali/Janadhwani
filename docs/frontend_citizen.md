# JANADHWANI: Citizen Frontend (Kannada-First UI)

## 1. Overview
The Janadhwani Citizen Portal is a modern, responsive, accessible Single Page Application (SPA) built using **React 18, Vite, and TypeScript**. Designed strictly with a **Kannada-first user experience (`kn` default)**, it empowers citizens of Karnataka to voice their public grievances in Kannada through text or spoken audio, receiving instant AI-guided triage, real-time civic classification feedback, and official tracking references.

---

## 2. Architecture & Design Principles

### 2.1 Kannada-First Language Policy
- **Citizen Paths**: Defaults to Kannada (`kn`) upon first load.
- **Language Switcher**: Provides seamless toggling between Kannada and English (`ಕನ್ನಡ | English`) accessible from the civic header.
- **Persistence**: User language preference is retained in `localStorage` under `janadhwani_preferred_lang`.
- **Typographic Grounding**: Typography is optimized with Google Fonts `Noto Sans Kannada` and high-contrast, accessible civic design standards (WCAG 2.1 AA compliant).

### 2.2 Civic Brand & Design Palette
- **Primary Navy (`#0f2b5c`, `#091b3a`)**: Institutional state government authority.
- **Civic Gold / Saffron (`#d97706`, `#fffbeb`)**: Karnataka cultural identity & civic action accent.
- **Emerald Green (`#059669`)**: Resolved status & registration confirmation.
- **Emergency Crimson (`#dc2626`)**: Critical urgency marker & live audio recording pulse.

---

## 3. Component Hierarchy

```
App (Router, LanguageProvider)
├── Header (Civic seal, Janadhwani brand title, Navigation, Language toggle button)
├── Main Content (Route-based)
│   ├── SubmitComplaintPage (Route: "/")
│   │   ├── CivicHero
│   │   ├── GrievanceForm
│   │   │   ├── VoiceRecorder (Audio capture, wave animation, Kannada transcription hook)
│   │   │   ├── QuickSuggestionChips (Common civic scenarios in Kannada)
│   │   │   ├── Textarea (Real-time character counter, Kannada input)
│   │   │   ├── WardDropdown (Bengaluru municipal wards in Kannada & English)
│   │   │   ├── AreaInput (Locality / Landmark)
│   │   │   ├── DurationOptions (Radio selector: today / 2-3 days / 1 week / 1 month)
│   │   │   └── SubmitButton (Interactive loading spinner)
│   │   ├── AIPreviewCard (Live client-side NLP preview for detected department, category & urgency)
│   │   └── SuccessCard (Tracking ID `JD-2026-XXXX`, Copy button, Urgency badge, Direct tracking link)
│   └── TrackComplaintPage (Route: "/track")
│       ├── TrackSearchForm (Search input by Tracking ID)
│       ├── ComplaintDetailCard
│       │   ├── Stepper (Registered -> Under Review -> Resolved)
│       │   ├── UrgencyBadge
│       │   ├── DetailsGrid (Ward, Area, Submission timestamp)
│       │   ├── OriginalGrievanceTextBox
│       │   └── BilingualSummariesGrid (TextRank Extractive KN + Structured Administrative EN)
└── Footer (Official municipal helpline numbers: BBMP 1533, BESCOM 1912, BWSSB 1916; Academic metadata)
```

---

## 4. Key Features

### 4.1 Voice-Based Grievance Submission
- Built via `VoiceRecorder.tsx`.
- Requests audio recording permission via the Web Audio / MediaDevices API.
- Displays animated waveform bars and elapsed duration timer (`MM:SS`).
- Integrates seamlessly into the speech-to-text pipeline (Phase 14) and transcribes Kannada speech directly into the grievance textarea.

### 4.2 Real-Time AI Intelligence Preview
- When citizens type their grievance (>= 12 characters), a debounced intelligence analyzer (`createClientFallbackAnalysis`) identifies:
  1. **Municipal Department**: e.g., BWSSB (ಜಲಮಂಡಳಿ), BESCOM (ವಿದ್ಯುತ್), BBMP (ರಸ್ತೆ/ನೈರ್ಮಲ್ಯ).
  2. **Grievance Category**: e.g., `pipeline_leakage`, `power_outage`, `pothole`.
  3. **Predicted Urgency Level**: `low`, `medium`, `high`, `critical`.
  4. **Duplicate Warning**: Notifies if a similar issue in the same ward is already clustered for administrative triage.

### 4.3 4-Stage Civic Tracking Stepper
- Visual lifecycle tracker mapping complaint progress:
  $$\text{ದಾಖಲಾಗಿದೆ (Registered)} \longrightarrow \text{ಪರಿಶೀಲನೆಯಲ್ಲಿದೆ (Under Review)} \longrightarrow \text{ಕ್ರಮ ಕೈಗೊಳ್ಳಲಾಗಿದೆ (Action Initiated)} \longrightarrow \text{ಪರಿಹರಿಸಲಾಗಿದೆ (Resolved)}$$
- Displays both Kannada extractive summary and structured English administrative brief side-by-side.

---

## 5. Verification & Testing

### 5.1 Automated Component & Workflow Tests (`CitizenWorkflow.test.tsx`)
Vitest test suite validates:
1. `renders Kannada-first by default with civic brand and navigation`: PASS
2. `switches between Kannada and English seamlessly`: PASS
3. `displays validation error if complaint text is too short`: PASS
4. `provides real-time AI preview for detected civic grievance entities`: PASS
5. `voice recorder toggles recording state and simulates speech-to-text`: PASS
6. `completes the full citizen submission lifecycle and shows tracking confirmation`: PASS
7. `navigates to tracking page and retrieves complaint status`: PASS

### 5.2 Build Verification
- TypeScript verification: `tsc --noEmit` $\rightarrow$ 0 errors.
- Production bundle: `vite build` $\rightarrow$ `dist/` (195.48 kB JS, 16.36 kB CSS).
