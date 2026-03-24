import React from 'react';
import { Link } from 'react-router-dom';

const Home = () => {
  return (
    <div className="flex flex-col">
      <div className="flex-1 flex items-center justify-center px-4 sm:px-6 lg:px-8 py-12">
        <div className="max-w-3xl mx-auto text-center">
          <h1 className="text-3xl sm:text-4xl font-semibold text-slate-100 mb-4 tracking-tight">
            AI Music Assistant
          </h1>
          <p className="text-slate-400 text-lg mb-2">
            From song to play guide — learn to play any song on piano.
          </p>
          <p className="text-slate-500 text-base max-w-xl mx-auto leading-relaxed mb-10">
            Upload your song (MP3, WAV, or MIDI) and get a step-by-step play guide and sheet music. 
            The system tells you which keys to press and when.
          </p>

          <div className="flex flex-wrap gap-3 justify-center">
            <Link
              to="/upload"
              className="inline-flex items-center justify-center gap-2 bg-accent-500 hover:bg-accent-600 text-white font-medium px-6 py-3 rounded-lg transition-colors text-sm"
            >
              Upload song & get play guide
            </Link>
            <Link
              to="/lyrics-to-notes"
              className="inline-flex items-center justify-center gap-2 border border-slate-500 hover:border-slate-400 text-slate-200 font-medium px-6 py-3 rounded-lg transition-colors text-sm"
            >
              Lyrics to notes & chords
            </Link>
          </div>

          <div className="mt-14 text-left">
            <h2 className="text-sm font-semibold text-slate-300 uppercase tracking-wider mb-6">How it works</h2>
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-8">
              <div>
                <span className="text-xs font-medium text-slate-500">Step 1</span>
                <h3 className="text-slate-100 font-medium mt-1">Upload</h3>
                <p className="text-slate-500 text-sm mt-1">Upload your song file (MP3, WAV, or MIDI).</p>
              </div>
              <div>
                <span className="text-xs font-medium text-slate-500">Step 2</span>
                <h3 className="text-slate-100 font-medium mt-1">Process</h3>
                <p className="text-slate-500 text-sm mt-1">We analyze the audio and generate a play guide and sheet music.</p>
              </div>
              <div>
                <span className="text-xs font-medium text-slate-500">Step 3</span>
                <h3 className="text-slate-100 font-medium mt-1">Learn & play</h3>
                <p className="text-slate-500 text-sm mt-1">Use the play guide and sheet music to learn the song.</p>
              </div>
            </div>
          </div>

          <div className="mt-12 modern-card rounded-xl p-6 text-left">
            <h2 className="text-sm font-semibold text-slate-300 uppercase tracking-wider mb-4">What you get</h2>
            <ul className="text-slate-400 text-sm space-y-3">
              <li><span className="text-slate-200 font-medium">Play guide (learn)</span> — At each second, which piano keys to press (right / left hand).</li>
              <li><span className="text-slate-200 font-medium">Play guide (CSV)</span> — Time, piano key, duration, and hand for follow-along or export.</li>
              <li><span className="text-slate-200 font-medium">Sheet music</span> — Staff notation as image and PDF.</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Home;
