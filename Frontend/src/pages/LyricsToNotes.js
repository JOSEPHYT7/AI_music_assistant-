import React, { useState } from 'react';
import { lyricsToNotes } from '../utils/api';
import InputCard from '../components/InputCard';
import OutputCard from '../components/OutputCard';

const LyricsToNotes = () => {
  const [lyrics, setLyrics] = useState('');
  const [result, setResult] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleSubmit = async () => {
    if (!lyrics.trim()) {
      setError('Please enter some lyrics.');
      return;
    }
    setError(null);
    setResult(null);
    setIsLoading(true);
    try {
      const data = await lyricsToNotes(lyrics.trim());
      setResult(data);
    } catch (err) {
      const msg = err.response?.data?.detail || err.message || 'Request failed. Is the backend running?';
      setError(msg);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen py-8 px-4 sm:px-6 lg:px-8">
      <div className="max-w-4xl mx-auto">
        <div className="mb-10 animate-fade-in">
          <h1 className="text-2xl font-semibold text-slate-100 mb-2">
            Lyrics to Notes
          </h1>
          <p className="text-slate-400 text-sm max-w-xl">
            Enter song lyrics and get the musical notes and chords for each line, with a piano keyboard reference.
          </p>
        </div>

        <InputCard title="Input Text (Song Lyrics)">
          <div className="space-y-4">
            <textarea
              value={lyrics}
              onChange={(e) => setLyrics(e.target.value)}
              placeholder="e.g. Twinkle, twinkle, little star&#10;How I wonder what you are&#10;Up above the world so high&#10;Like a diamond in the sky"
              rows={8}
              className="w-full px-4 py-3 rounded-lg bg-slate-800/60 border border-slate-600 text-slate-200 placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-accent-500/50 focus:border-accent-500 text-sm resize-y"
            />
            {error && (
              <div className="text-red-300 text-sm bg-red-900/30 border border-red-800/50 p-3 rounded-lg">
                {error}
              </div>
            )}
            <button
              onClick={handleSubmit}
              disabled={isLoading || !lyrics.trim()}
              className="w-full bg-accent-500 hover:bg-accent-600 disabled:bg-slate-700 disabled:text-slate-500 text-white font-medium py-3 px-4 rounded-lg transition-colors text-sm"
            >
              {isLoading ? 'Getting notes…' : 'Get notes & chords'}
            </button>
          </div>
        </InputCard>

        {result && (
          <div className="mt-8 space-y-6">
            <OutputCard title="OUTPUT">
              <div className="rounded-lg p-6 bg-slate-800/40 border border-slate-700/50 space-y-6">
                {result.keyboard_image_base64 && (
                  <div className="flex justify-center">
                    <img
                      src={`data:image/png;base64,${result.keyboard_image_base64}`}
                      alt="Piano keyboard"
                      className="max-w-full h-auto rounded border border-slate-600"
                    />
                  </div>
                )}
                {result.lines && result.lines.length > 0 && (
                  <div className="space-y-4">
                    <p className="text-slate-400 text-sm font-medium">For each line:</p>
                    {result.lines.map((item, index) => (
                      <div
                        key={index}
                        className="pl-3 border-l-2 border-accent-500/50 space-y-1"
                      >
                        <p className="text-slate-200 font-medium">{item.lyric}</p>
                        <p className="text-slate-300 text-sm">
                          <span className="text-slate-500">Musical Notes: </span>
                          <span className="font-mono">{item.notes}</span>
                        </p>
                        <p className="text-slate-300 text-sm">
                          <span className="text-slate-500">Chords: </span>
                          <span>{item.chords}</span>
                        </p>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </OutputCard>
          </div>
        )}
      </div>
    </div>
  );
};

export default LyricsToNotes;
