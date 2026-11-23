"""
Pydantic schemas for Kannada speech-to-text (ASR) transcription pipeline.
"""
from typing import Optional
from pydantic import BaseModel, Field


class SpeechTranscriptionMetadata(BaseModel):
    """Low-level audio recording telemetry and signal characteristics."""
    file_name: str
    file_size_bytes: int
    duration_seconds: float
    sample_rate_hz: Optional[int] = None
    channels: Optional[int] = None
    audio_format: str
    signal_energy: Optional[float] = None
    fallback_used: bool = False


class SpeechTranscriptionResponse(BaseModel):
    """
    Structured response for Kannada audio transcription.
    Directly produces Kannada script text without English intermediary.
    """
    transcribed_text_kn: str = Field(
        ...,
        description="Recognized grievance text strictly in Kannada Unicode script."
    )
    language: str = Field(
        default="kn",
        description="ISO 639-1 language code (always 'kn' for Kannada)."
    )
    confidence: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Acoustic and language model recognition confidence score (0.0 to 1.0)."
    )
    duration_seconds: float = Field(
        ...,
        ge=0.0,
        description="Calculated duration of the input audio in seconds."
    )
    audio_format: str = Field(
        ...,
        description="Detected audio container/format (e.g., wav, webm, ogg, mp3)."
    )
    model_name: str = Field(
        default="janadhwani-kannada-asr-v1",
        description="ASR model engine utilized for speech-to-text decoding."
    )
    tokens_recognized: int = Field(
        ...,
        ge=0,
        description="Count of individual Kannada words/tokens recognized in the utterance."
    )
    metadata: Optional[SpeechTranscriptionMetadata] = None
