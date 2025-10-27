import React from 'react';

const KeyboardBackground = () => {
  return (
    <div className="fixed inset-0 pointer-events-none z-0">
      {/* Floating Music Notes */}
      <div className="absolute top-1/4 left-1/4 text-4xl opacity-20 animate-float">
        🎵
      </div>
      <div className="absolute top-1/3 right-1/4 text-3xl opacity-15 animate-float" style={{ animationDelay: '2s' }}>
        🎼
      </div>
      <div className="absolute bottom-1/4 left-1/3 text-5xl opacity-10 animate-float" style={{ animationDelay: '4s' }}>
        🎹
      </div>
      <div className="absolute top-1/2 right-1/3 text-2xl opacity-20 animate-float" style={{ animationDelay: '1s' }}>
        🎤
      </div>
      <div className="absolute bottom-1/3 right-1/4 text-3xl opacity-15 animate-float" style={{ animationDelay: '3s' }}>
        🎶
      </div>
      
      {/* Animated Piano Keys */}
      <div className="absolute bottom-0 left-0 w-full h-32 opacity-10">
        <div className="flex h-full">
          {Array.from({ length: 24 }, (_, i) => (
            <div
              key={i}
              className={`flex-1 border-r border-white/20 ${
                [1, 3, 6, 8, 10, 13, 15, 18, 20, 22].includes(i)
                  ? 'bg-black/30 h-3/4 self-end'
                  : 'bg-white/20 h-full'
              }`}
              style={{
                animation: `keyboard-glow ${2 + (i % 3)}s ease-in-out infinite alternate`,
                animationDelay: `${i * 0.1}s`
              }}
            />
          ))}
        </div>
      </div>
      
      {/* Gradient Orbs */}
      <div className="absolute top-1/4 left-1/6 w-64 h-64 bg-gradient-to-r from-primary-500/10 to-secondary-500/10 rounded-full blur-3xl animate-pulse-slow"></div>
      <div className="absolute bottom-1/4 right-1/6 w-80 h-80 bg-gradient-to-r from-secondary-500/10 to-accent-500/10 rounded-full blur-3xl animate-pulse-slow" style={{ animationDelay: '2s' }}></div>
      <div className="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 w-96 h-96 bg-gradient-to-r from-accent-500/5 to-primary-500/5 rounded-full blur-3xl animate-pulse-slow" style={{ animationDelay: '4s' }}></div>
    </div>
  );
};

export default KeyboardBackground;
