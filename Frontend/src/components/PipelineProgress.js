import React from 'react';

const PIPELINE_STEPS = [
  'Pitch detection',
  'Note representation',
  'Chord detection',
  'Key detection',
  'Sheet music generation',
];

function formatElapsed(seconds) {
  if (seconds == null || seconds < 0) return '—';
  const m = Math.floor(seconds / 60);
  const s = Math.floor(seconds % 60);
  return `${m}m ${s}s`;
}

const PipelineProgress = ({ estimatedTimeText, progressPercent, currentStepIndex, elapsedSeconds, completedInSeconds }) => {
  return (
    <div className="modern-card rounded-xl p-6 sm:p-8 max-w-2xl mx-auto mt-8 animate-fade-in">
      <h3 className="text-base font-semibold text-slate-100 mb-3">Processing pipeline</h3>
      <p className="text-amber-200/90 text-sm mb-3">
        Please be patient — this process may take several minutes. Do not close or leave this page.
      </p>
      <p className="text-slate-400 text-sm mb-2">{estimatedTimeText}</p>
      {elapsedSeconds != null && (
        <p className="text-accent-400 text-sm font-medium mb-4">
          {completedInSeconds != null
            ? `Completed in ${formatElapsed(completedInSeconds)}`
            : `Time elapsed: ${formatElapsed(elapsedSeconds)}`}
        </p>
      )}

      <div className="w-full h-2 bg-slate-700 rounded-full overflow-hidden mb-6">
        <div
          className="h-full bg-accent-500 rounded-full transition-all duration-500 ease-out"
          style={{ width: `${Math.min(100, progressPercent)}%` }}
        />
      </div>

      <ul className="space-y-2">
        {PIPELINE_STEPS.map((label, index) => {
          const allDone = progressPercent >= 100;
          const isDone = allDone || index < currentStepIndex;
          const isActive = !allDone && index === currentStepIndex;
          return (
            <li
              key={label}
              className={`flex items-center gap-3 px-3 py-2 rounded-lg text-sm transition-colors ${
                isActive
                  ? 'bg-accent-500/15 border border-accent-500/30 text-slate-100'
                  : isDone
                  ? 'bg-slate-800/40 text-slate-400'
                  : 'bg-slate-800/20 text-slate-500'
              }`}
            >
              <span className="flex-shrink-0 w-6 h-6 rounded-full flex items-center justify-center text-xs font-medium bg-slate-700 text-slate-300">
                {isDone ? '✓' : index + 1}
              </span>
              <span className={isActive ? 'font-medium' : ''}>{label}</span>
            </li>
          );
        })}
      </ul>
    </div>
  );
};

export default PipelineProgress;
export { PIPELINE_STEPS };
