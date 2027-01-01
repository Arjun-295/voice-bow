import React, { useState, useEffect, useRef } from 'react';
import { Mic, MicOff } from 'lucide-react';

interface MicButtonProps {
  onTranscriptComplete: (text: string) => void;
  disabled?: boolean;
}

export const MicButton: React.FC<MicButtonProps> = ({ onTranscriptComplete, disabled }) => {
  const [isListening, setIsListening] = useState(false);
  const [interimText, setInterimText] = useState('');
  const recognitionRef = useRef<any>(null);

  useEffect(() => {
    const SpeechRecognition =
      (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;

    if (SpeechRecognition) {
      const recognition = new SpeechRecognition();
      recognition.continuous = false;
      recognition.interimResults = true;
      recognition.lang = 'en-US';

      recognition.onresult = (event: any) => {
        let transcript = '';
        for (let i = event.resultIndex; i < event.results.length; ++i) {
          transcript += event.results[i][0].transcript;
        }
        setInterimText(transcript);
        if (event.results[0].isFinal) {
          setIsListening(false);
          onTranscriptComplete(transcript);
        }
      };

      recognition.onerror = (event: any) => {
        console.error('[VoicePilot STT] Speech error:', event.error);
        setIsListening(false);
      };

      recognition.onend = () => {
        setIsListening(false);
      };

      recognitionRef.current = recognition;
    }
  }, [onTranscriptComplete]);

  const toggleListening = () => {
    if (disabled) return;

    if (isListening) {
      recognitionRef.current?.stop();
      setIsListening(false);
    } else {
      setInterimText('');
      try {
        recognitionRef.current?.start();
        setIsListening(true);
      } catch (err) {
        console.error('Failed to start speech recognition:', err);
      }
    }
  };

  return (
    <div className="mic-section">
      <button
        className={`mic-button ${isListening ? 'listening' : ''}`}
        onClick={toggleListening}
        disabled={disabled}
        title={isListening ? 'Stop listening' : 'Start listening'}
      >
        {isListening ? <MicOff size={32} /> : <Mic size={32} />}
      </button>

      <span style={{ fontSize: '0.85rem', fontWeight: 600, color: isListening ? '#f87171' : '#94a3b8' }}>
        {isListening ? 'Listening... Speak your command' : 'Click microphone to speak'}
      </span>

      <div className="transcription-box">
        {interimText || 'e.g. "Search Google for React tutorials"'}
      </div>
    </div>
  );
};
