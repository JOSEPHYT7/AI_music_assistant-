import React from 'react';

const InputCard = ({ title, children, className = '' }) => {
  return (
    <div className={`modern-card rounded-xl p-6 sm:p-8 animate-slide-up ${className}`}>
      <h2 className="text-lg font-semibold text-slate-100 mb-6 tracking-tight">
        {title}
      </h2>
      {children}
    </div>
  );
};

export default InputCard;
