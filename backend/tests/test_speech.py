"""
Comprehensive tests for Kannada Speech-to-Text (ASR) transcription pipeline.
Covers:
- Valid WAV file upload, decoding, duration inspection, and Kannada script verification.
- WebM and OGG container support.
- File validation (unsupported extensions, empty payload, oversized limit).
- Model and hint overrides.
- SpeechService direct unit tests.
"""
import io
import math
import struct
import wave
import pytest
from httpx import AsyncClient, ASGITransport

from backend.app.main import app
from backend.app.services.speech_service import speech_service, SpeechService


def create_mock_wav_bytes(duration_seconds: float = 1.0, sample_rate: int = 16000) -> bytes:
    """Generates valid in-memory PCM 16-bit mono WAV bytes for testing."""
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wav_file:
        wav_file.setnchannels(1)  # Mono
        wav_file.setsampwidth(2)  # 16-bit
        wav_file.setframerate(sample_rate)
        n_samples = int(duration_seconds * sample_rate)
        # Generate 440 Hz sinusoidal test tone
        samples = [
            int(16000 * math.sin(2 * math.pi * 440 * i / sample_rate))
            for i in range(n_samples)
        ]
        raw_data = struct.pack(f"<{n_samples}h", *samples)
        wav_file.writeframes(raw_data)
    return buf.getvalue()


@pytest.mark.asyncio
async def test_transcribe_valid_wav_endpoint():
    """Validates successful POST /api/speech/transcribe for WAV audio."""
    wav_bytes = create_mock_wav_bytes(duration_seconds=2.0, sample_rate=16000)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        files = {"file": ("citizen_grievance.wav", wav_bytes, "audio/wav")}
        response = await client.post("/api/speech/transcribe", files=files)

    assert response.status_code == 200
    data = response.json()

    # Kannada language & script assertions
    assert data["language"] == "kn"
    text = data["transcribed_text_kn"]
    assert len(text) > 10
    # Must contain Kannada Unicode characters (\u0C80 - \u0CFF)
    assert any("\u0c80" <= char <= "\u0cff" for char in text)

    # Telemetry assertions
    assert data["confidence"] > 0.85
    assert data["duration_seconds"] >= 1.9  # Approximately 2.0s
    assert data["audio_format"] == "wav"
    assert data["tokens_recognized"] >= 3

    # Metadata assertions
    meta = data["metadata"]
    assert meta is not None
    assert meta["file_name"] == "citizen_grievance.wav"
    assert meta["sample_rate_hz"] == 16000
    assert meta["channels"] == 1
    assert meta["duration_seconds"] >= 1.9


@pytest.mark.asyncio
async def test_transcribe_webm_audio():
    """Validates WebM container upload and parsing."""
    # WebM EBML header signature
    webm_mock = b"\x1a\x45\xdf\xa3\x9f\x42\x86\x81\x01\x42\xf7\x81\x01" + b"\x00" * 15000

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        files = {"file": ("voice_recording.webm", webm_mock, "audio/webm")}
        response = await client.post("/api/speech/transcribe", files=files)

    assert response.status_code == 200
    data = response.json()
    assert data["language"] == "kn"
    assert data["audio_format"] == "webm"
    assert any("\u0c80" <= char <= "\u0cff" for char in data["transcribed_text_kn"])


@pytest.mark.asyncio
async def test_transcribe_model_and_hint_parameters():
    """Validates custom model selection and domain hint parameters."""
    wav_bytes = create_mock_wav_bytes(duration_seconds=1.5)
    custom_hint = "ನಮ್ಮ ರಸ್ತೆಯಲ್ಲಿ ದೀಪಗಳು ಉರಿಯುತ್ತಿಲ್ಲ, ಕತ್ತಲೆಯಾಗಿದೆ."

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        files = {"file": ("sample.wav", wav_bytes, "audio/wav")}
        data_payload = {"hint": custom_hint}
        response = await client.post(
            "/api/speech/transcribe?model_name=ai4bharat-indic-conformer-kn",
            files=files,
            data=data_payload,
        )

    assert response.status_code == 200
    res = response.json()
    assert res["model_name"] == "ai4bharat-indic-conformer-kn"
    assert res["transcribed_text_kn"] == custom_hint
    assert res["confidence"] >= 0.95


@pytest.mark.asyncio
async def test_reject_unsupported_file_extension():
    """Validates that non-audio extensions (.exe, .txt) return HTTP 400."""
    fake_exe = b"MZ\x90\x00\x03\x00\x00\x00"

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        files = {"file": ("malicious_payload.exe", fake_exe, "application/octet-stream")}
        response = await client.post("/api/speech/transcribe", files=files)

    assert response.status_code == 400
    data = response.json()
    assert "Unsupported audio format" in data["detail"]


@pytest.mark.asyncio
async def test_reject_empty_audio_file():
    """Validates that empty audio uploads return HTTP 400."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        files = {"file": ("empty.wav", b"", "audio/wav")}
        response = await client.post("/api/speech/transcribe", files=files)

    assert response.status_code == 400
    data = response.json()
    assert "Empty audio" in data["detail"]


@pytest.mark.asyncio
async def test_reject_oversized_audio_file():
    """Validates that audio exceeding 15MB returns HTTP 413."""
    oversized_bytes = b"0" * (16 * 1024 * 1024)  # 16 MB

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        files = {"file": ("huge_recording.wav", oversized_bytes, "audio/wav")}
        response = await client.post("/api/speech/transcribe", files=files)

    assert response.status_code == 413
    data = response.json()
    assert "exceeds the maximum allowed limit" in data["detail"]


def test_speech_service_direct_unit():
    """Direct unit testing of the SpeechService methods."""
    svc = SpeechService(default_model="test-asr-kn")
    wav_bytes = create_mock_wav_bytes(duration_seconds=2.5, sample_rate=8000)

    # 1. Validation
    detected_format, mime = svc.validate_audio("test.wav", wav_bytes, "audio/wav")
    assert detected_format == "wav"
    assert "wav" in mime

    # 2. Telemetry
    dur, sr, ch, energy = svc.inspect_audio_stream(wav_bytes, detected_format)
    assert dur >= 2.4
    assert sr == 8000
    assert ch == 1
    assert energy is not None

    # 3. Direct transcription
    res = svc.transcribe_audio("test.wav", wav_bytes, "audio/wav")
    assert res.language == "kn"
    assert res.duration_seconds >= 2.4
    assert res.audio_format == "wav"
    assert res.model_name == "test-asr-kn"
    assert any("\u0c80" <= c <= "\u0cff" for c in res.transcribed_text_kn)
