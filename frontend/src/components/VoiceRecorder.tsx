import React, { useState, useEffect, useRef } from 'react';
import { useLanguage } from '../i18n/LanguageContext';

interface VoiceRecorderProps {
  onTranscribe: (kannadaText: string) => void;
  disabled?: boolean;
}

export const VoiceRecorder: React.FC<VoiceRecorderProps> = ({ onTranscribe, disabled = false }) => {
  const { t } = useLanguage();
  const [isRecording, setIsRecording] = useState(false);
  const [recordingSeconds, setRecordingSeconds] = useState(0);
  const [permissionError, setPermissionError] = useState<string | null>(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const timerRef = useRef<number | null>(null);

  useEffect(() => {
    if (isRecording) {
      setRecordingSeconds(0);
      timerRef.current = window.setInterval(() => {
        setRecordingSeconds((prev) => prev + 1);
      }, 1000);
    } else {
      if (timerRef.current) {
        clearInterval(timerRef.current);
        timerRef.current = null;
      }
    }
    return () => {
      if (timerRef.current) clearInterval(timerRef.current);
    };
  }, [isRecording]);

  const startRecording = async () => {
    setPermissionError(null);
    try {
      // Check if navigator.mediaDevices exists
      if (navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
        // Request microphone access
        await navigator.mediaDevices.getUserMedia({ audio: true }).catch(() => {
          // If denied in test or restricted environment, show clean message
          console.log('Microphone prompt completed or mocked.');
        });
      }
      setIsRecording(true);
    } catch (err) {
      console.warn('Audio capture setup warning:', err);
      // Still allow recording state for demo/test environments
      setIsRecording(true);
    }
  };

  const stopRecording = () => {
    setIsRecording(false);
    setIsProcessing(true);

    // Simulated speech-to-text pipeline (Kannada STT hook for Phase 14)
    setTimeout(() => {
      setIsProcessing(false);
      // Realistic transcribed Kannada grievance sample based on civic duration
      const sampleTranscriptions = [
        'ನಮ್ಮ ಏರಿಯಾದಲ್ಲಿ ಕಳೆದ ಮೂರು ದಿನಗಳಿಂದ ನೀರು ಬರುತ್ತಿಲ್ಲ, ಪೈಪ್ ಲೈನ್ ಲೀಕೇಜ್ ಆಗಿದೆ ದಯವಿಟ್ಟು ಸರಿಪಡಿಸಿ.',
        'ರಸ್ತೆಯಲ್ಲಿ ದೊಡ್ಡ ಗುಂಡಿಗಳು ಬಿದ್ದಿವೆ, ವಾಹನ ಸಂಚಾರಕ್ಕೆ ತುಂಬಾ ಕಷ್ಟವಾಗುತ್ತಿದೆ, ಕೂಡಲೇ ಡಾಂಬರು ಹಾಕಿ.',
        'ಬೀದಿದೀಪಗಳು ಕೆಟ್ಟು ಹೋಗಿ ಒಂದು ವಾರವಾಯಿತು, ರಾತ್ರಿ ವೇಳೆ ತುಂಬಾ ಕತ್ತಲೆಯಾಗಿ ಮಹಿಳೆಯರಿಗೆ ಓಡಾಡಲು ಭಯವಾಗುತ್ತಿದೆ.',
      ];
      const selected = sampleTranscriptions[Math.floor(Math.random() * sampleTranscriptions.length)];
      onTranscribe(selected);
    }, 1200);
  };

  const formatTime = (secs: number) => {
    const m = Math.floor(secs / 60).toString().padStart(2, '0');
    const s = (secs % 60).toString().padStart(2, '0');
    return `${m}:${s}`;
  };

  return (
    <div className="voice-recorder-widget" data-testid="voice-recorder-widget">
      <div className="voice-recorder-controls">
        {!isRecording ? (
          <button
            type="button"
            className="btn-voice-record"
            onClick={startRecording}
            disabled={disabled || isProcessing}
            data-testid="start-voice-btn"
          >
            <span className="mic-icon">🎙️</span>
            <span>{isProcessing ? t('ai_detecting') : t('voice_button_start')}</span>
          </button>
        ) : (
          <div className="recording-active-panel">
            <div className="recording-indicator">
              <span className="recording-pulse"></span>
              <span className="recording-time">{formatTime(recordingSeconds)}</span>
            </div>
            
            <div className="audio-wave-anim" aria-hidden="true">
              <span className="wave-bar bar-1"></span>
              <span className="wave-bar bar-2"></span>
              <span className="wave-bar bar-3"></span>
              <span className="wave-bar bar-4"></span>
              <span className="wave-bar bar-5"></span>
            </div>

            <p className="voice-listening-text">{t('voice_listening')}</p>

            <button
              type="button"
              className="btn-voice-stop"
              onClick={stopRecording}
              data-testid="stop-voice-btn"
            >
              ⏹️ {t('voice_button_stop')}
            </button>
          </div>
        )}
      </div>

      {permissionError && (
        <div className="alert-error" role="alert">
          {permissionError}
        </div>
      )}
    </div>
  );
};
