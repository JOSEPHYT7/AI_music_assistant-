import React, { useState } from 'react';
import InputCard from '../components/InputCard';
import OutputCard from '../components/OutputCard';
import Loader from '../components/Loader';
import { generateFromLyrics, getLyricsResult, getMockLyricsResult } from '../utils/api';

const LyricsInput = () => {
  const [lyrics, setLyrics] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  const handleGenerate = async () => {
    if (!lyrics.trim()) {
      setError('Please enter some lyrics');
      return;
    }

    setIsLoading(true);
    setError('');
    setResult(null);

    try {
      // Try real API first
      const response = await generateFromLyrics(lyrics);
      
      if (response.session_id) {
        // Wait for processing to complete and get results
        const maxAttempts = 30; // 30 seconds max
        let attempts = 0;
        
        while (attempts < maxAttempts) {
          try {
            const result = await getLyricsResult(response.session_id);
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
      const mockResult = await getMockLyricsResult();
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
            Lyrics to Music
          </h1>
          <p className="text-gray-300 text-xl max-w-2xl mx-auto">
            Enter your song lyrics and let AI generate the musical accompaniment
          </p>
        </div>

        <InputCard title="Enter Your Lyrics">
          <div className="space-y-4">
            <textarea
              value={lyrics}
              onChange={(e) => setLyrics(e.target.value)}
              placeholder="Type your song lyrics here...&#10;&#10;Example:&#10;Twinkle twinkle little star&#10;How I wonder what you are&#10;Up above the world so high&#10;Like a diamond in the sky"
              className="w-full h-64 p-6 bg-dark-800/50 border border-primary-500/30 rounded-2xl text-white placeholder-gray-400 resize-none focus:outline-none focus:ring-2 focus:ring-primary-500/50 focus:border-primary-500/50 transition-all duration-300 backdrop-blur-sm"
            />
            
            {error && (
              <div className="text-red-300 text-sm bg-red-500 bg-opacity-20 p-3 rounded-lg">
                {error}
              </div>
            )}

            <button
              onClick={handleGenerate}
              disabled={isLoading}
              className="w-full bg-gradient-to-r from-primary-500 to-primary-600 hover:from-primary-400 hover:to-primary-500 disabled:from-gray-600 disabled:to-gray-700 text-white font-bold py-4 px-8 rounded-2xl transition-all duration-300 transform hover:scale-105 hover:shadow-2xl hover:shadow-primary-500/25 disabled:transform-none disabled:shadow-none"
            >
              {isLoading ? 'Generating...' : 'Generate Musical Notes'}
            </button>
          </div>
        </InputCard>

        {isLoading && <Loader message="Analyzing lyrics and generating music..." />}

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

export default LyricsInput;
