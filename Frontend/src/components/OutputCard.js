import React from 'react';

const OutputCard = ({ title, children, className = "" }) => {
  return (
    <div className={`modern-card rounded-3xl p-8 shadow-2xl mt-8 animate-fade-in ${className}`}>
      <h3 className="text-2xl font-bold gradient-text mb-6 flex items-center">
        <span className="mr-3 text-3xl animate-bounce-slow">🎼</span>
        {title}
        <span className="ml-3 text-3xl animate-bounce-slow" style={{ animationDelay: '0.5s' }}>🎵</span>
      </h3>
      {children}
    </div>
  );
};

export default OutputCard;
