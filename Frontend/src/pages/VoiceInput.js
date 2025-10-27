import React, { useState, useRef } from 'react';
import InputCard from '../components/InputCard';
import OutputCard from '../components/OutputCard';
import Loader from '../components/Loader';
import WaveformAnimation from '../components/WaveformAnimation';
import { generateFromVoice, getVoiceResult, getMockVoiceResult } from '../utils/api';

const VoiceInput = () => {
  const [isRecording, setIsRecording] = useState(false);
  const [audioBlob, setAudioBlob] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [recordingTime, setRecordingTime] = useState(0);
  const [audioStream, setAudioStream] = useState(null);
  
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);
  const timerRef = useRef(null);

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      setAudioStream(stream);
      mediaRecorderRef.current = new MediaRecorder(stream);
      audioChunksRef.current = [];

      mediaRecorderRef.current.ondataavailable = (event) => {
        audioChunksRef.current.push(event.data);
      };

      mediaRecorderRef.current.onstop = () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/wav' });
        setAudioBlob(audioBlob);
        stream.getTracks().forEach(track => track.stop());
        setAudioStream(null);
      };

      mediaRecorderRef.current.start();
      setIsRecording(true);
      setRecordingTime(0);
      
      // Start timer
      timerRef.current = setInterval(() => {
        setRecordingTime(prev => prev + 1);
      }, 1000);

    } catch (err) {
      setError('Microphone access denied. Please allow microphone access and try again.');
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
      setAudioStream(null);
      clearInterval(timerRef.current);
    }
  };

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  const handleGenerate = async () => {
    if (!audioBlob) {
      setError('Please record some audio first');
      return;
    }

    setIsLoading(true);
    setError('');
    setResult(null);

    try {
      // Try real API first
      const response = await generateFromVoice(audioBlob);
      
      if (response.session_id) {
        // Wait for processing to complete and get results
        const maxAttempts = 30; // 30 seconds max
        let attempts = 0;
        
        while (attempts < maxAttempts) {
          try {
            const result = await getVoiceResult(response.session_id);
            if (result.status === 'completed') {
              setResult({
                notes: result.notes,
                chords: result.chords,
                sheetUrl: "/placeholder-sheet.png"
              });
              break;
            }
          } catch (err) {
            // Continue polling
          }
          
          await new Promise(resolve => setTimeout(resolve, 1000)); // Wait 1 second
          attempts++;
        }
        
        if (attempts >= maxAttempts) {
          throw new Error('Processing timeout');
        }
      } else {
        // Direct result (simplified API)
        setResult(response);
      }
    } catch (err) {
      console.log('API failed, using mock data:', err);
      // Fallback to mock data for demo
      const mockResult = await getMockVoiceResult();
      setResult(mockResult);
    } finally {
      setIsLoading(false);
    }
  };

  const handleDownloadPDF = () => {
    // Placeholder for PDF download functionality
    alert('PDF download functionality will be implemented with backend integration');
  };

  return (
    <div className="min-h-screen py-8 px-4 sm:px-6 lg:px-8">
      <div className="max-w-4xl mx-auto">
        <div className="text-center mb-12 animate-fade-in">
          <h1 className="text-4xl md:text-5xl font-bold gradient-text mb-6">
            Voice to Music
          </h1>
          <p className="text-gray-300 text-xl max-w-2xl mx-auto">
            Record your humming or singing to generate musical notation
          </p>
        </div>

        <InputCard title="Record Your Voice">
          <div className="space-y-6">
            {/* Recording Controls */}
            <div className="text-center">
              {!isRecording ? (
                <button
                  onClick={startRecording}
                  className="bg-gradient-to-r from-red-500 to-red-600 hover:from-red-400 hover:to-red-500 text-white font-bold py-5 px-10 rounded-full transition-all duration-300 transform hover:scale-105 hover:shadow-2xl hover:shadow-red-500/25 flex items-center space-x-3 mx-auto text-lg animate-pulse-glow"
                >
                  <span className="text-2xl animate-bounce">🎤</span>
                  <span>Start Recording</span>
                </button>
              ) : (
                <button
                  onClick={stopRecording}
                  className="bg-gradient-to-r from-gray-500 to-gray-600 hover:from-gray-400 hover:to-gray-500 text-white font-bold py-5 px-10 rounded-full transition-all duration-300 transform hover:scale-105 hover:shadow-2xl hover:shadow-gray-500/25 flex items-center space-x-3 mx-auto text-lg"
                >
                  <span className="text-2xl">⏹️</span>
                  <span>Stop Recording</span>
                </button>
              )}
            </div>

            {/* Recording Status */}
            {isRecording && (
              <div className="text-center">
                <p className="text-white text-lg mb-2">Recording... {formatTime(recordingTime)}</p>
                <WaveformAnimation isRecording={isRecording} audioStream={audioStream} />
              </div>
            )}

            {/* Ready to Record Indicator */}
            {!isRecording && !audioBlob && (
              <div className="text-center py-4">
                <div className="inline-flex items-center space-x-2 text-gray-400">
                  <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
                  <span className="text-sm">Ready to record</span>
                </div>
              </div>
            )}

            {/* Audio Preview */}
            {audioBlob && !isRecording && (
              <div className="text-center">
                <p className="text-white text-lg mb-4">Recording Complete ({formatTime(recordingTime)})</p>
                <audio controls className="w-full max-w-md mx-auto">
                  <source src={URL.createObjectURL(audioBlob)} type="audio/wav" />
                  Your browser does not support the audio element.
                </audio>
              </div>
            )}

            {error && (
              <div className="text-red-300 text-sm bg-red-500 bg-opacity-20 p-3 rounded-lg">
                {error}
              </div>
            )}

            <button
              onClick={handleGenerate}
              disabled={isLoading || !audioBlob}
              className="w-full bg-gradient-to-r from-secondary-500 to-secondary-600 hover:from-secondary-400 hover:to-secondary-500 disabled:from-gray-600 disabled:to-gray-700 text-white font-bold py-4 px-8 rounded-2xl transition-all duration-300 transform hover:scale-105 hover:shadow-2xl hover:shadow-secondary-500/25 disabled:transform-none disabled:shadow-none"
            >
              {isLoading ? 'Processing Audio...' : 'Generate Musical Notes'}
            </button>
          </div>
        </InputCard>

        {isLoading && <Loader message="Processing audio and generating music..." />}

        {result && (
          <div className="space-y-6">
            <OutputCard title="Generated Musical Notes">
              <div className="bg-gradient-to-r from-dark-800/50 to-dark-700/50 rounded-2xl p-6 border border-primary-500/20">
                <pre className="text-white font-mono text-xl leading-relaxed">{result.notes}</pre>
              </div>
            </OutputCard>

            <OutputCard title="Chord Progression">
              <div className="bg-gradient-to-r from-dark-800/50 to-dark-700/50 rounded-2xl p-6 border border-secondary-500/20">
                <p className="text-white text-2xl font-bold text-center">{result.chords}</p>
              </div>
            </OutputCard>

            <OutputCard title="Sheet Music Preview">
              <div className="bg-gradient-to-r from-dark-800/50 to-dark-700/50 rounded-2xl p-8 text-center border border-accent-500/20">
                <div className="text-8xl mb-6 animate-bounce-slow">🎼</div>
                <p className="text-gray-300 mb-6 text-lg">
                  Sheet music preview will be displayed here
                </p>
                <button
                  onClick={handleDownloadPDF}
                  className="bg-gradient-to-r from-accent-500 to-accent-600 hover:from-accent-400 hover:to-accent-500 text-white font-bold py-3 px-8 rounded-xl transition-all duration-300 transform hover:scale-105 hover:shadow-2xl hover:shadow-accent-500/25"
                >
                  Download PDF
                </button>
              </div>
            </OutputCard>
          </div>
        )}
      </div>
    </div>
  );
};

export default VoiceInput;
