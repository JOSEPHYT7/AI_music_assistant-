import React from 'react';

const About = () => {
  return (
    <div className="min-h-screen py-8 px-4 sm:px-6 lg:px-8">
      <div className="max-w-4xl mx-auto">
        <div className="text-center mb-12">
          <h1 className="text-3xl md:text-4xl font-bold text-white mb-4">
            About AI Music Assistant
          </h1>
          <p className="text-gray-300 text-lg">
            Transforming the way we create and understand music through artificial intelligence
          </p>
        </div>

        {/* Project Description */}
        <div className="glass-effect rounded-2xl p-8 mb-8">
          <h2 className="text-2xl font-bold text-white mb-6">Project Overview</h2>
          <p className="text-gray-300 text-lg leading-relaxed mb-6">
            The AI Music Assistant is an innovative project that bridges the gap between human creativity and 
            musical composition. Our system can analyze lyrics or voice recordings and automatically generate 
            corresponding musical notes, chord progressions, and professional sheet music.
          </p>
          <p className="text-gray-300 text-lg leading-relaxed">
            This project demonstrates the power of modern AI technologies in creative applications, making 
            music composition accessible to everyone, regardless of their musical training or experience.
          </p>
        </div>

        {/* Features */}
        <div className="glass-effect rounded-2xl p-8 mb-8">
          <h2 className="text-2xl font-bold text-white mb-6">Key Features</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="space-y-4">
              <div className="flex items-start space-x-3">
                <span className="text-2xl">🎵</span>
                <div>
                  <h3 className="text-lg font-semibold text-white">Lyrics Analysis</h3>
                  <p className="text-gray-300">AI-powered analysis of song lyrics to generate appropriate musical accompaniment</p>
                </div>
              </div>
              <div className="flex items-start space-x-3">
                <span className="text-2xl">🎤</span>
                <div>
                  <h3 className="text-lg font-semibold text-white">Voice Recognition</h3>
                  <p className="text-gray-300">Advanced speech-to-music conversion using state-of-the-art audio processing</p>
                </div>
              </div>
              <div className="flex items-start space-x-3">
                <span className="text-2xl">🎼</span>
                <div>
                  <h3 className="text-lg font-semibold text-white">Sheet Music Generation</h3>
                  <p className="text-gray-300">Automatic generation of professional sheet music in PDF format</p>
                </div>
              </div>
            </div>
            <div className="space-y-4">
              <div className="flex items-start space-x-3">
                <span className="text-2xl">🎹</span>
                <div>
                  <h3 className="text-lg font-semibold text-white">Chord Progression</h3>
                  <p className="text-gray-300">Intelligent chord progression suggestions based on musical theory</p>
                </div>
              </div>
              <div className="flex items-start space-x-3">
                <span className="text-2xl">📱</span>
                <div>
                  <h3 className="text-lg font-semibold text-white">Responsive Design</h3>
                  <p className="text-gray-300">Modern, mobile-friendly interface that works on all devices</p>
                </div>
              </div>
              <div className="flex items-start space-x-3">
                <span className="text-2xl">⚡</span>
                <div>
                  <h3 className="text-lg font-semibold text-white">Real-time Processing</h3>
                  <p className="text-gray-300">Fast and efficient processing for immediate results</p>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Technologies */}
        <div className="glass-effect rounded-2xl p-8 mb-8">
          <h2 className="text-2xl font-bold text-white mb-6">Technologies Used</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            <div>
              <h3 className="text-lg font-semibold text-white mb-4">Frontend</h3>
              <ul className="space-y-2 text-gray-300">
                <li>• React.js - Modern UI framework</li>
                <li>• Tailwind CSS - Utility-first styling</li>
                <li>• React Router - Client-side routing</li>
                <li>• HTML5 Audio API - Voice recording</li>
                <li>• Axios - HTTP client</li>
              </ul>
            </div>
            <div>
              <h3 className="text-lg font-semibold text-white mb-4">Backend & AI</h3>
              <ul className="space-y-2 text-gray-300">
                <li>• PyTorch - Deep learning framework</li>
                <li>• Whisper ASR - Speech recognition</li>
                <li>• Music21 - Music analysis and generation</li>
                <li>• Python - Backend development</li>
                <li>• FastAPI - REST API framework</li>
              </ul>
            </div>
          </div>
        </div>

        {/* Team */}
        <div className="glass-effect rounded-2xl p-8 mb-8">
          <h2 className="text-2xl font-bold text-white mb-6">Development Team</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="text-center">
              <div className="text-4xl mb-4">👨‍💻</div>
              <h3 className="text-lg font-semibold text-white">Student Developers</h3>
              <p className="text-gray-300">Computer Science Engineering Students</p>
            </div>
            <div className="text-center">
              <div className="text-4xl mb-4">👨‍🏫</div>
              <h3 className="text-lg font-semibold text-white">Project Guide</h3>
              <p className="text-gray-300">Faculty Supervisor</p>
            </div>
          </div>
        </div>

        {/* Future Enhancements */}
        <div className="glass-effect rounded-2xl p-8">
          <h2 className="text-2xl font-bold text-white mb-6">Future Enhancements</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="flex items-center space-x-3">
              <span className="text-xl">🎸</span>
              <span className="text-gray-300">Multiple instrument support</span>
            </div>
            <div className="flex items-center space-x-3">
              <span className="text-xl">🎨</span>
              <span className="text-gray-300">Customizable music styles</span>
            </div>
            <div className="flex items-center space-x-3">
              <span className="text-xl">🔊</span>
              <span className="text-gray-300">Audio playback functionality</span>
            </div>
            <div className="flex items-center space-x-3">
              <span className="text-xl">☁️</span>
              <span className="text-gray-300">Cloud storage integration</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default About;
