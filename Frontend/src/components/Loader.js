import React from 'react';

const Loader = ({ message = "Generating music..." }) => {
  return (
    <div className="flex flex-col items-center justify-center p-12">
      <div className="relative">
        {/* Spinning music note with glow */}
        <div className="w-20 h-20 border-4 border-primary-500/30 border-t-primary-500 rounded-full animate-spin shadow-lg shadow-primary-500/20"></div>
        <div className="absolute inset-0 flex items-center justify-center">
          <span className="text-4xl music-note animate-pulse">🎵</span>
        </div>
        {/* Outer glow ring */}
        <div className="absolute inset-0 w-20 h-20 border-2 border-secondary-500/20 rounded-full animate-ping"></div>
      </div>
      
      {/* Loading text with gradient */}
      <p className="gradient-text text-xl font-semibold mt-6 text-center">{message}</p>
      
      {/* Enhanced animated dots */}
      <div className="flex space-x-2 mt-4">
        <div className="w-3 h-3 bg-primary-500 rounded-full animate-bounce shadow-lg shadow-primary-500/30"></div>
        <div className="w-3 h-3 bg-secondary-500 rounded-full animate-bounce shadow-lg shadow-secondary-500/30" style={{ animationDelay: '0.1s' }}></div>
        <div className="w-3 h-3 bg-accent-500 rounded-full animate-bounce shadow-lg shadow-accent-500/30" style={{ animationDelay: '0.2s' }}></div>
      </div>
      
      {/* Progress bar */}
      <div className="w-64 h-1 bg-dark-700 rounded-full mt-6 overflow-hidden">
        <div className="h-full bg-gradient-to-r from-primary-500 to-secondary-500 rounded-full animate-pulse"></div>
      </div>
    </div>
  );
};

export default Loader;
