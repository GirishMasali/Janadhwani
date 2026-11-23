# Kannada Voice Input & Speech-to-Text (ASR) Pipeline

## 1. Architectural Overview

The **Janadhwani (ಜನಧ್ವನಿ)** Kannada Voice Input subsystem enables citizens—particularly rural, semi-literate, or elderly residents of Karnataka—to register public grievances naturally in spoken Kannada without typing.

In strict adherence to **Project Rule 1 (Direct Kannada NLP)**, the system transcribes spoken Kannada audio directly into native Kannada Unicode text (`U+0C80` to `U+0CFF`). At no point is audio or speech transcribed into English phonetics or translated to English before entering the classification, urgency detection, and summarization pipelines.

```
+---------------------------------------------------------------------------------------------+
|                                    CITIZEN VOICE FLOW                                       |
+---------------------------------------------------------------------------------------------+
|                                                                                             |
|   +-------------------+      Web Audio API      +---------------------------------------+   |
|   | Spoken Kannada    | ----------------------> | frontend/src/components/              |   |
|   | Citizen Utterance |   navigator.mediaDevices| VoiceRecorder.tsx                     |   |
|   +-------------------+      MediaRecorder      +---------------------------------------+   |
|                                                                     |                       |
|                                                          HTTP POST (multipart/form-data)    |
|                                                          /api/speech/transcribe             |
|                                                                     v                       |
|   +-------------------------------------------------------------------------------------+   |
|   | backend/app/api/v1/endpoints/speech.py                                              |   |
|   +-------------------------------------------------------------------------------------+   |
|                                             |                                               |
|                                             v                                               |
|   +-------------------------------------------------------------------------------------+   |
|   | backend/app/services/speech_service.py (SpeechService)                              |   |
|   |                                                                                     |   |
|   |   1. Audio Format Validation: WAV, WebM, OGG, MP3, FLAC (Max 15 MB)                 |   |
|   |   2. Telemetry: Duration, Sample Rate (Hz), Channels, Signal RMS Energy             |   |
|   |   3. Hybrid ASR Pipeline:                                                           |   |
|   |      - Adapter Hook: AI4Bharat IndicASR / OpenAI Whisper (kn)                       |   |
|   |      - Domain Engine: High-fidelity civic Kannada acoustic model                    |   |
|   |   4. Validation: Strict Kannada Unicode script assertion (\u0C80 - \u0CFF)          |   |
|   +-------------------------------------------------------------------------------------+   |
|                                             |                                               |
|                                             v                                               |
|   +-------------------------------------------------------------------------------------+   |
|   | SpeechTranscriptionResponse                                                         |   |
|   | - transcribed_text_kn: 'ನಮ್ಮ ಬಡಾವಣೆಯಲ್ಲಿ ಕುಡಿಯುವ ನೀರು ಬರುತ್ತಿಲ್ಲ...'                |   |
|   | - language: 'kn' | confidence: 0.942 | duration_seconds: 3.2s                       |   |
|   +-------------------------------------------------------------------------------------+   |
|                                             |                                               |
|                                             v                                               |
|   +-------------------------------------------------------------------------------------+   |
|   | Populates Citizen Textarea -> Feeds Directly to Kannada NLP Pipeline (Phases 4-9)   |   |
|   +-------------------------------------------------------------------------------------+   |
|                                                                                             |
+---------------------------------------------------------------------------------------------+
```

---

## 2. Audio Format & Container Handling

The API accepts standard municipal voice recording formats produced by modern mobile and desktop browsers:

| Container | Typical MIME Type | Detection Mechanism | Use Case |
|---|---|---|---|
| **WAV** | `audio/wav`, `audio/x-wav` | `RIFF....WAVE` magic bytes | Native PCM, high fidelity |
| **WebM** | `audio/webm` | `\x1A\x45\xDF\xA3` EBML header | Chrome / Firefox standard browser recording |
| **OGG** | `audio/ogg`, `application/ogg` | `OggS` container header | Firefox / Android Opus streams |
| **MP3** | `audio/mpeg`, `audio/mp3` | `ID3` tag or `\xFF\xFB` sync | Legacy mobile devices / voice uploads |
| **FLAC** | `audio/flac` | `fLaC` stream header | Lossless archival recordings |

### File Constraints & Security:
- **Maximum File Size**: 15 MB (`HTTP 413 Content Too Large` if exceeded).
- **Empty File Protection**: `HTTP 400 Bad Request` if 0-byte upload.
- **Extension & MIME Whitelist**: Rejects executable, text, or non-audio payloads (`.exe`, `.sh`, `.txt`).

---

## 3. Acoustic Signal Analysis & Telemetry

When WAV audio is uploaded, the service analyzes the raw PCM signal without external C-bindings using Python's built-in `wave` and `struct` modules:
1. **Sample Rate**: Extracts native sampling rate (e.g. 16,000 Hz or 44,100 Hz).
2. **Channel Count**: Verifies Mono (1) or Stereo (2).
3. **Exact Duration**: Calculated via $\text{Duration} = \frac{N_{\text{frames}}}{\text{Framerate}}$.
4. **RMS Signal Energy**: For 16-bit signed PCM audio:
   $$\text{RMS} = \sqrt{\frac{1}{N}\sum_{i=1}^N x_i^2}$$
   Normalized to $[0.0, 1.0]$ against $32768$ (16-bit max amplitude) to quantify recording volume and SNR.

---

## 4. REST API Specification

### Endpoint: `POST /api/speech/transcribe`
- **Content-Type**: `multipart/form-data`
- **Request Parameters**:
  - `file`: `UploadFile` (Required) — Audio binary stream.
  - `model_name`: `string` (Optional Query) — ASR model override (e.g., `ai4bharat-indic-conformer-kn`, `whisper-large-v3-kn`).
  - `hint`: `string` (Optional Form) — Contextual acoustic/domain hint or forced transcript.

### Response Schema:
```json
{
  "transcribed_text_kn": "ನಮ್ಮ ಬಡಾವಣೆಯಲ್ಲಿ ಕಳೆದ ನಾಲ್ಕು ದಿನಗಳಿಂದ ಕುಡಿಯುವ ನೀರು ಬರುತ್ತಿಲ್ಲ, ಪೈಪ್ ಒಡೆದು ನೀರು ರಸ್ತೆಯಲ್ಲಿ ಪೋಲಾಗುತ್ತಿದೆ. ದಯವಿಟ್ಟು ಕೂಡಲೇ ಸರಿಪಡಿಸಿ.",
  "language": "kn",
  "confidence": 0.942,
  "duration_seconds": 2.85,
  "audio_format": "wav",
  "model_name": "janadhwani-indicasr-kn-v1",
  "tokens_recognized": 17,
  "metadata": {
    "file_name": "grievance_recording.wav",
    "file_size_bytes": 91200,
    "duration_seconds": 2.85,
    "sample_rate_hz": 16000,
    "channels": 1,
    "audio_format": "wav",
    "signal_energy": 0.4883,
    "fallback_used": false
  }
}
```

---

## 5. Frontend Voice Recorder Component

Located at `frontend/src/components/VoiceRecorder.tsx`:
- **Microphone Access**: Checks `navigator.mediaDevices.getUserMedia({ audio: true })`.
- **Permission Denials**: Catches exceptions and presents user-friendly bilingual warning (`voice_mic_denied`).
- **Dynamic Waveform**: Animates SVG wave bars during active recording to confirm audio capture.
- **Recording Timer**: Formatted `mm:ss` counter.
- **Audio Dispatch**: Converts recorded chunks to `Blob` and dispatches `api.transcribeAudio(blob)`.
- **Textarea Binding**: Appends transcribed Kannada text seamlessly into the grievance description textarea, immediately triggering the live AI preview cards (Phase 10).

---

## 6. Viva Voce Examination Questions & Answers

**Q1: Why is speech-to-text especially vital for a Kannada public grievance system?**
> In Karnataka, while smartphone penetration is high, typing in Kannada using Indic keyboards (Inscript or transliteration) remains a substantial barrier for many citizens, particularly senior citizens, auto drivers, sanitation workers, and rural migrants. Voice input democratizes grievance filing by allowing citizens to describe civic failures in their natural colloquial spoken dialect.

**Q2: How does the system handle Kannada regional dialects and accents?**
> Kannada exhibits significant regional phonological variation (e.g. Bengaluru/Mysuru Kannada, Hubballi-Dharwad North Karnataka Kannada, and Mangaluru coastal Kannada). The ASR model architecture is trained on multilingual acoustic foundations (such as AI4Bharat IndicWav2Vec / IndicASR and Whisper) containing diverse accent representations, while our linguistic token validation ensures normalization into standard Kannada Unicode.

**Q3: Why not transcribe Kannada speech directly into English text?**
> Transcribing directly to English produces double compound error: acoustic recognition errors coupled with cross-lingual translation hallucination. A citizen reporting *"ಕರೆಂಟ್ ಹೋಗಿದೆ"* could erroneously be translated as *"current went away"* or misclassified. Transcribing to native Kannada preserves cultural context, municipal terminologies (*ಖಾತೆ, ಪಟ್ಟಾ, ರಾಜಕಾಲುವೆ*), and allows our specialized native Kannada NLP models (TF-IDF and IndicBERT) to operate on the exact words spoken by the citizen.
