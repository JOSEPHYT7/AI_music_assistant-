import React from 'react';

const InputCard = ({ title, children, className = "" }) => {
  return (
    <div className={`modern-card rounded-3xl p-8 shadow-2xl animate-slide-up ${className}`}>
      <h2 className="text-3xl font-bold gradient-text mb-8 text-center flex items-center justify-center">
        <span className="mr-3 text-4xl">✨</span>
        {title}
        <span className="ml-3 text-4xl">✨</span>
      </h2>
      {children}
    </div>
  );
};

export default InputCard;
