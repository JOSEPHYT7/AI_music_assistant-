import React from 'react';

const OutputCard = ({ title, children, className = '' }) => {
  return (
    <div className={`modern-card rounded-xl p-6 sm:p-8 mt-6 animate-fade-in ${className}`}>
      <h3 className="text-base font-semibold text-slate-100 mb-4 tracking-tight">
        {title}
      </h3>
      {children}
    </div>
  );
};

export default OutputCard;
