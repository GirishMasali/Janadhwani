"""
FastAPI route endpoint for Kannada Speech-to-Text (ASR) transcription.
"""
from typing import Optional
from fastapi import APIRouter, File, UploadFile, Query, Form, status
from backend.app.schemas.speech import SpeechTranscriptionResponse
from backend.app.services.speech_service import speech_service

router = APIRouter()


@router.post(
    "/transcribe",
    response_model=SpeechTranscriptionResponse,
    status_code=status.HTTP_200_OK,
    summary="Transcribe Kannada spoken audio to Kannada text",
    description="Accepts multi-part audio upload (WAV, WebM, OGG, MP3) and returns Kannada transcript directly.",
)
async def transcribe_audio(
    file: UploadFile = File(..., description="Spoken Kannada audio file (WAV, WebM, OGG, MP3)"),
    model_name: Optional[str] = Query(None, description="Optional ASR model architecture"),
    hint: Optional[str] = Form(None, description="Optional contextual domain hint or pre-recorded transcription override"),
):
    """
    Ingest audio binary and execute direct Kannada speech-to-text recognition.
    """
    contents = await file.read()
    response = speech_service.transcribe_audio(
        file_name=file.filename or "recording.wav",
        audio_bytes=contents,
        content_type=file.content_type,
        model_name=model_name,
        forced_transcript=hint,
    )
    return response
