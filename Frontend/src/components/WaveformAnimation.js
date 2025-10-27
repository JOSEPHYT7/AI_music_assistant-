import React, { useState, useEffect, useRef } from 'react';

const WaveformAnimation = ({ isRecording, audioStream }) => {
  const [audioData, setAudioData] = useState(new Array(64).fill(0));
  const [frequencyData, setFrequencyData] = useState(new Array(16).fill(0));
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [audioLevel, setAudioLevel] = useState(0);
  const [dominantFrequency, setDominantFrequency] = useState(0);
  const animationRef = useRef();
  const analyserRef = useRef();
  const dataArrayRef = useRef();

  useEffect(() => {
    if (isRecording && audioStream) {
      startAudioAnalysis();
    } else {
      stopAudioAnalysis();
    }

    return () => {
      stopAudioAnalysis();
    };
  }, [isRecording, audioStream]);

  const startAudioAnalysis = () => {
    if (!audioStream) return;

    try {
      const audioContext = new (window.AudioContext || window.webkitAudioContext)();
      const analyser = audioContext.createAnalyser();
      const source = audioContext.createMediaStreamSource(audioStream);
      
      analyser.fftSize = 256;
      analyser.smoothingTimeConstant = 0.7;
      
      source.connect(analyser);
      
      analyserRef.current = analyser;
      dataArrayRef.current = new Uint8Array(analyser.frequencyBinCount);
      
      setIsAnalyzing(true);
      animate();
    } catch (error) {
      console.error('Error starting audio analysis:', error);
    }
  };

  const stopAudioAnalysis = () => {
    if (animationRef.current) {
      cancelAnimationFrame(animationRef.current);
    }
    setIsAnalyzing(false);
  };

  const animate = () => {
    if (!isAnalyzing || !analyserRef.current) return;

    analyserRef.current.getByteFrequencyData(dataArrayRef.current);
    
    // Calculate overall audio level
    const total = dataArrayRef.current.reduce((sum, val) => sum + val, 0);
    const avgLevel = total / dataArrayRef.current.length / 255;
    setAudioLevel(avgLevel);
    
    // Find dominant frequency
    let maxIndex = 0;
    let maxValue = 0;
    for (let i = 0; i < dataArrayRef.current.length; i++) {
      if (dataArrayRef.current[i] > maxValue) {
        maxValue = dataArrayRef.current[i];
        maxIndex = i;
      }
    }
    setDominantFrequency(maxIndex / dataArrayRef.current.length);
    
    // Process frequency data for circular visualization
    const newAudioData = [];
    const newFrequencyData = [];
    
    // Create 64 points for smooth circular visualization
    for (let i = 0; i < 64; i++) {
      const index = Math.floor((i / 64) * dataArrayRef.current.length);
      newAudioData.push(dataArrayRef.current[index] / 255);
    }
    
    // Create 16 frequency bands for color analysis
    for (let i = 0; i < 16; i++) {
      const start = Math.floor((i / 16) * dataArrayRef.current.length);
      const end = Math.floor(((i + 1) / 16) * dataArrayRef.current.length);
      let sum = 0;
      for (let j = start; j < end; j++) {
        sum += dataArrayRef.current[j];
      }
      newFrequencyData.push(sum / (end - start) / 255);
    }
    
    setAudioData(newAudioData);
    setFrequencyData(newFrequencyData);
    
    animationRef.current = requestAnimationFrame(animate);
  };

  const getCircleRadius = (value, index) => {
    if (!isRecording) return 60;
    const baseRadius = 60;
    const maxRadius = 120;
    return baseRadius + (value * maxRadius);
  };

  const getFrequencyColor = (frequencyIndex) => {
    const intensity = frequencyData[frequencyIndex] || 0;
    
    if (intensity < 0.2) {
      return '#22c55e'; // Green for low frequencies
    } else if (intensity < 0.4) {
      return '#3b82f6'; // Blue for mid-low frequencies
    } else if (intensity < 0.6) {
      return '#8b5cf6'; // Purple for mid frequencies
    } else if (intensity < 0.8) {
      return '#ec4899'; // Pink for mid-high frequencies
    } else {
      return '#f59e0b'; // Orange for high frequencies
    }
  };

  const getPulseIntensity = () => {
    if (!isRecording) return 0;
    return Math.min(audioLevel * 3, 1);
  };

  const getCircleColor = () => {
    if (!isRecording) return '#6b7280';
    
    // Color based on dominant frequency
    if (dominantFrequency < 0.2) {
      return '#22c55e'; // Green for bass
    } else if (dominantFrequency < 0.4) {
      return '#3b82f6'; // Blue for low-mid
    } else if (dominantFrequency < 0.6) {
      return '#8b5cf6'; // Purple for mid
    } else if (dominantFrequency < 0.8) {
      return '#ec4899'; // Pink for high-mid
    } else {
      return '#f59e0b'; // Orange for high frequencies
    }
  };

  return (
    <div className="flex flex-col items-center justify-center py-8 space-y-6">
      {/* Modern Circular Voice Input Animation */}
      <div className="relative">
        {/* Outer pulsing rings */}
        {isRecording && (
          <>
            <div 
              className="absolute inset-0 rounded-full border-2 animate-ping"
              style={{
                borderColor: getCircleColor(),
                opacity: getPulseIntensity() * 0.8,
                width: '200px',
                height: '200px',
                left: '50%',
                top: '50%',
                transform: 'translate(-50%, -50%)'
              }}
            />
            <div 
              className="absolute inset-0 rounded-full border-2 animate-ping"
              style={{
                borderColor: getCircleColor(),
                opacity: getPulseIntensity() * 0.6,
                width: '160px',
                height: '160px',
                left: '50%',
                top: '50%',
                transform: 'translate(-50%, -50%)',
                animationDelay: '0.5s'
              }}
            />
            <div 
              className="absolute inset-0 rounded-full border-2 animate-ping"
              style={{
                borderColor: getCircleColor(),
                opacity: getPulseIntensity() * 0.4,
                width: '120px',
                height: '120px',
                left: '50%',
                top: '50%',
                transform: 'translate(-50%, -50%)',
                animationDelay: '1s'
              }}
            />
          </>
        )}

        {/* Main circular visualization */}
        <div className="relative w-40 h-40 flex items-center justify-center">
          <svg
            width="160"
            height="160"
            viewBox="0 0 160 160"
            className="transform -rotate-90"
          >
            {/* Background circle */}
            <circle
              cx="80"
              cy="80"
              r="60"
              fill="none"
              stroke="rgba(255, 255, 255, 0.1)"
              strokeWidth="2"
            />

            {/* Dynamic circular bars */}
            {audioData.map((value, index) => {
              const angle = (index / audioData.length) * 360;
              const radius = getCircleRadius(value, index);
              const x1 = 80 + Math.cos((angle * Math.PI) / 180) * 60;
              const y1 = 80 + Math.sin((angle * Math.PI) / 180) * 60;
              const x2 = 80 + Math.cos((angle * Math.PI) / 180) * radius;
              const y2 = 80 + Math.sin((angle * Math.PI) / 180) * radius;
              
              const frequencyIndex = Math.floor((index / audioData.length) * 16);
              const color = getFrequencyColor(frequencyIndex);
              
              return (
                <line
                  key={index}
                  x1={x1}
                  y1={y1}
                  x2={x2}
                  y2={y2}
                  stroke={color}
                  strokeWidth={isRecording ? 3 : 1}
                  opacity={isRecording ? 0.8 + value * 0.2 : 0.3}
                  style={{
                    filter: isRecording ? `drop-shadow(0 0 ${value * 8}px ${color})` : 'none',
                    transition: 'all 0.1s ease-out'
                  }}
                />
              );
            })}

            {/* Center microphone icon */}
            <circle
              cx="80"
              cy="80"
              r="25"
              fill={isRecording ? getCircleColor() : 'rgba(107, 114, 128, 0.3)'}
              style={{
                filter: isRecording ? `drop-shadow(0 0 ${getPulseIntensity() * 15}px ${getCircleColor()})` : 'none',
                transition: 'all 0.3s ease-out'
              }}
            />
            <text
              x="80"
              y="90"
              textAnchor="middle"
              fontSize="20"
              fill="white"
              className="transform rotate-90"
            >
              🎤
            </text>
          </svg>
        </div>

        {/* Frequency spectrum bars around the circle */}
        {isRecording && (
          <div className="absolute inset-0 flex items-center justify-center">
            <div className="frequency-ring">
              {frequencyData.map((value, index) => {
                const angle = (index / frequencyData.length) * 360;
                const radius = 90 + value * 30;
                const x = 80 + Math.cos((angle * Math.PI) / 180) * radius;
                const y = 80 + Math.sin((angle * Math.PI) / 180) * radius;
                const color = getFrequencyColor(index);
                
                return (
                  <div
                    key={index}
                    className="frequency-dot"
                    style={{
                      position: 'absolute',
                      left: `${x - 2}px`,
                      top: `${y - 2}px`,
                      width: '4px',
                      height: '4px',
                      backgroundColor: color,
                      borderRadius: '50%',
                      boxShadow: `0 0 ${value * 10}px ${color}`,
                      opacity: 0.6 + value * 0.4,
                      transition: 'all 0.1s ease-out'
                    }}
                  />
                );
              })}
            </div>
          </div>
        )}
      </div>

      {/* Status Text */}
      <div className="text-center">
        <p className="text-white text-xl font-medium mb-2">
          {isRecording ? 'Listening...' : 'Ready to record'}
        </p>
        {isRecording && (
          <div className="space-y-1">
            <p className="text-gray-400 text-sm">
              Speak or hum into your microphone
            </p>
            <div className="flex items-center justify-center space-x-2">
              <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
              <span className="text-green-400 text-xs font-medium">
                Audio detected: {Math.round(audioLevel * 100)}%
              </span>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default WaveformAnimation;
