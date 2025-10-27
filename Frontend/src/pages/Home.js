import React from 'react';
import { Link } from 'react-router-dom';

const Home = () => {
  return (
    <div className="flex flex-col">
      {/* Hero Section */}
      <div className="flex-1 flex items-center justify-center px-4 sm:px-6 lg:px-8">
        <div className="max-w-4xl mx-auto text-center">
          {/* Main Title */}
          <div className="mb-12 animate-fade-in">
            <h1 className="text-5xl md:text-7xl font-bold gradient-text mb-6 text-center">
              AI Music Assistant
            </h1>
            <div className="text-2xl md:text-3xl text-white mb-8 text-center font-light">
              End-to-End Musical Notes, Chords, and Music Sheet Generation
            </div>
            <p className="text-xl text-gray-300 max-w-3xl mx-auto leading-relaxed text-center">
              Transform your lyrics or voice recordings into beautiful musical compositions. 
              Our AI-powered system generates notes, chords, and professional sheet music automatically.
            </p>
          </div>

          {/* Feature Cards */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8 mb-16">
            <div className="modern-card rounded-3xl p-8 text-left animate-scale-in hover:scale-105 transition-transform duration-300">
              <div className="text-5xl mb-6 animate-bounce-slow">📝</div>
              <h3 className="text-2xl font-bold gradient-text mb-4">Lyrics Input</h3>
              <p className="text-gray-300 text-lg leading-relaxed">
                Type your song lyrics and let our AI generate the perfect musical accompaniment with notes and chords.
              </p>
            </div>
            <div className="modern-card rounded-3xl p-8 text-left animate-scale-in hover:scale-105 transition-transform duration-300" style={{ animationDelay: '0.2s' }}>
              <div className="text-5xl mb-6 animate-bounce-slow" style={{ animationDelay: '1s' }}>🎤</div>
              <h3 className="text-2xl font-bold gradient-text mb-4">Voice Input</h3>
              <p className="text-gray-300 text-lg leading-relaxed">
                Hum or sing your melody and our system will transcribe it into musical notation and sheet music.
              </p>
            </div>
          </div>

          {/* Action Buttons */}
          <div className="flex flex-col sm:flex-row gap-6 justify-center mb-16">
            <Link
              to="/lyrics"
              className="group bg-gradient-to-r from-primary-500 to-primary-600 hover:from-primary-400 hover:to-primary-500 text-white font-bold py-5 px-10 rounded-2xl transition-all duration-300 transform hover:scale-105 hover:shadow-2xl hover:shadow-primary-500/25 flex items-center justify-center space-x-3 text-lg"
            >
              <span className="text-2xl group-hover:animate-bounce">📝</span>
              <span>Try with Lyrics</span>
            </Link>
            <Link
              to="/voice"
              className="group bg-gradient-to-r from-secondary-500 to-secondary-600 hover:from-secondary-400 hover:to-secondary-500 text-white font-bold py-5 px-10 rounded-2xl transition-all duration-300 transform hover:scale-105 hover:shadow-2xl hover:shadow-secondary-500/25 flex items-center justify-center space-x-3 text-lg"
            >
              <span className="text-2xl group-hover:animate-bounce">🎤</span>
              <span>Try with Voice</span>
            </Link>
          </div>

          {/* Instructions */}
          <div className="modern-card rounded-3xl p-8 max-w-4xl mx-auto animate-slide-up">
            <h3 className="text-2xl font-bold gradient-text mb-8 text-center">How it works</h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-8 text-center">
              <div className="group">
                <div className="text-4xl mb-4 group-hover:animate-bounce">1️⃣</div>
                <h4 className="text-lg font-semibold text-white mb-2">Input</h4>
                <p className="text-gray-300">Input your lyrics or record your voice</p>
              </div>
              <div className="group">
                <div className="text-4xl mb-4 group-hover:animate-bounce" style={{ animationDelay: '0.2s' }}>2️⃣</div>
                <h4 className="text-lg font-semibold text-white mb-2">Process</h4>
                <p className="text-gray-300">AI processes and generates musical elements</p>
              </div>
              <div className="group">
                <div className="text-4xl mb-4 group-hover:animate-bounce" style={{ animationDelay: '0.4s' }}>3️⃣</div>
                <h4 className="text-lg font-semibold text-white mb-2">Download</h4>
                <p className="text-gray-300">Download your sheet music as PDF</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Home;
