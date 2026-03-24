import React from 'react';

const About = () => {
  return (
    <div className="min-h-screen py-10 px-4 sm:px-6 lg:px-8">
      <div className="max-w-3xl mx-auto">
        <div className="mb-10">
          <h1 className="text-2xl font-semibold text-slate-100 mb-2">
            About AI Music Assistant
          </h1>
          <p className="text-slate-400 text-sm">
            Turn any song into a play guide so you can learn to play it on piano.
          </p>
        </div>

        <div className="modern-card rounded-xl p-6 mb-6">
          <h2 className="text-sm font-semibold text-slate-200 uppercase tracking-wider mb-4">Project overview</h2>
          <p className="text-slate-400 text-sm leading-relaxed mb-4">
            The AI Music Assistant takes a song file (MP3, WAV, or MIDI) and processes it to generate a
            <span className="text-slate-200 font-medium"> play guide</span> and <span className="text-slate-200 font-medium">sheet music</span>.
            The play guide tells you at each moment which piano keys to press (right hand and left hand).
          </p>
          <p className="text-slate-400 text-sm leading-relaxed">
            You get a text learning guide (by second) and a CSV with time, piano key, duration, and hand — plus
            simple sheet music as image and PDF. The system uses pitch detection and note segmentation to build
            these outputs from your uploaded song.
          </p>
        </div>

        <div className="modern-card rounded-xl p-6 mb-6">
          <h2 className="text-sm font-semibold text-slate-200 uppercase tracking-wider mb-4">Key features</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <h3 className="text-slate-100 font-medium text-sm mt-2">Song upload</h3>
              <p className="text-slate-500 text-xs mt-0.5">Upload MP3, WAV, or MIDI — one file, one play guide.</p>
            </div>
            <div>
              <h3 className="text-slate-100 font-medium text-sm mt-2">Play guide (learn)</h3>
              <p className="text-slate-500 text-xs mt-0.5">At each second, which keys to press (right/left hand).</p>
            </div>
            <div>
              <h3 className="text-slate-100 font-medium text-sm mt-2">Play guide (CSV)</h3>
              <p className="text-slate-500 text-xs mt-0.5">Time, piano key, duration, hand — download and use anywhere.</p>
            </div>
            <div>
              <h3 className="text-slate-100 font-medium text-sm mt-2">Sheet music</h3>
              <p className="text-slate-500 text-xs mt-0.5">Staff notation as image and PDF.</p>
            </div>
            <div>
              <h3 className="text-slate-100 font-medium text-sm mt-2">Key & chords</h3>
              <p className="text-slate-500 text-xs mt-0.5">Detected key and chord information from the song.</p>
            </div>
            <div>
              <h3 className="text-slate-100 font-medium text-sm mt-2">Processing</h3>
              <p className="text-slate-500 text-xs mt-0.5">Pitch detection and note segmentation on the backend.</p>
            </div>
          </div>
        </div>

        <div className="modern-card rounded-xl p-6 mb-6">
          <h2 className="text-sm font-semibold text-slate-200 uppercase tracking-wider mb-4">Technologies</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
            <div>
              <h3 className="text-slate-200 font-medium text-sm mb-2">Frontend</h3>
              <ul className="text-slate-500 text-xs space-y-1">
                <li>React.js, Tailwind CSS, React Router, Axios</li>
              </ul>
            </div>
            <div>
              <h3 className="text-slate-200 font-medium text-sm mb-2">Backend</h3>
              <ul className="text-slate-500 text-xs space-y-1">
                <li>CREPE (pitch detection), Music21, Python, FastAPI</li>
              </ul>
            </div>
          </div>
        </div>

        <div className="modern-card rounded-xl p-6 mb-6">
          <h2 className="text-sm font-semibold text-slate-200 uppercase tracking-wider mb-4">Team</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
            <div>
              <h3 className="text-slate-100 font-medium text-sm">Student developers</h3>
              <p className="text-slate-500 text-xs mt-0.5">Computer Science Engineering</p>
            </div>
            <div>
              <h3 className="text-slate-100 font-medium text-sm">Project guide</h3>
              <p className="text-slate-500 text-xs mt-0.5">Faculty supervisor</p>
            </div>
          </div>
        </div>

        <div className="modern-card rounded-xl p-6">
          <h2 className="text-sm font-semibold text-slate-200 uppercase tracking-wider mb-4">Future enhancements</h2>
          <ul className="text-slate-400 text-sm space-y-2">
            <li>Multiple instrument support</li>
            <li>Play-along audio</li>
            <li>Mobile-friendly practice view</li>
            <li>Save and share play guides</li>
          </ul>
        </div>
      </div>
    </div>
  );
};

export default About;
