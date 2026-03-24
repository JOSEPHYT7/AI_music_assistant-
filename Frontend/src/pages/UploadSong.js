import React, { useState, useRef, useEffect } from 'react';
import InputCard from '../components/InputCard';
import OutputCard from '../components/OutputCard';
import PipelineProgress from '../components/PipelineProgress';
import { processAudio } from '../utils/api';
import { PIPELINE_STEPS } from '../components/PipelineProgress';

const ALLOWED_EXT = ['.mp3', '.wav', '.mid', '.midi'];
const ESTIMATED_SECONDS = 300; // 5 min for progress simulation
const PROGRESS_CAP = 95; // cap simulated progress until request completes

function parseCsv(csvText) {
  if (!csvText || !csvText.trim()) return { headers: [], rows: [] };
  const lines = csvText.trim().split(/\r?\n/);
  const headers = lines[0] ? lines[0].split(',').map((h) => h.trim()) : [];
  const rows = lines.slice(1).map((line) => line.split(',').map((c) => c.trim()));
  return { headers, rows };
}

function getEstimatedTimeText(file) {
  if (!file?.size) return 'Estimated time: typically 2–5 minutes (depends on song length).';
  const mb = file.size / (1024 * 1024);
  const min = Math.max(2, Math.min(8, Math.ceil(mb * 2)));
  return `Estimated time: about ${min}–${min + 2} minutes (song ~${mb.toFixed(1)} MB). Please wait…`;
}

const UploadSong = () => {
  const [file, setFile] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [progressPercent, setProgressPercent] = useState(0);
  const [currentStepIndex, setCurrentStepIndex] = useState(0);
  const [elapsedSeconds, setElapsedSeconds] = useState(0);
  const [completedInSeconds, setCompletedInSeconds] = useState(null);
  const fileInputRef = useRef(null);
  const progressIntervalRef = useRef(null);
  const startTimeRef = useRef(0);

  const onFileSelect = (e) => {
    const chosen = e.target.files?.[0];
    if (!chosen) return;
    const ext = '.' + (chosen.name || '').split('.').pop()?.toLowerCase();
    if (!ALLOWED_EXT.includes(ext)) {
      setError(`Please choose a song file: ${ALLOWED_EXT.join(', ')}`);
      return;
    }
    setError('');
    setFile(chosen);
    setResult(null);
  };

  const clearFile = () => {
    setFile(null);
    setResult(null);
    if (fileInputRef.current) fileInputRef.current.value = '';
  };

  // Simulate pipeline progress while waiting for API
  useEffect(() => {
    if (!isLoading) {
      if (progressIntervalRef.current) {
        clearInterval(progressIntervalRef.current);
        progressIntervalRef.current = null;
      }
      return;
    }
    startTimeRef.current = Date.now();
    setProgressPercent(0);
    setCurrentStepIndex(0);
    setElapsedSeconds(0);
    setCompletedInSeconds(null);

    progressIntervalRef.current = setInterval(() => {
      const elapsed = (Date.now() - startTimeRef.current) / 1000;
      setElapsedSeconds(Math.floor(elapsed));
      const p = Math.min(PROGRESS_CAP, (elapsed / ESTIMATED_SECONDS) * 100);
      setProgressPercent(p);
      const step = Math.min(PIPELINE_STEPS.length - 1, Math.floor((p / 100) * PIPELINE_STEPS.length));
      setCurrentStepIndex(step);
    }, 800);

    return () => {
      if (progressIntervalRef.current) clearInterval(progressIntervalRef.current);
    };
  }, [isLoading]);

  const handleProcess = async () => {
    if (!file) {
      setError('Please select a song file (MP3, WAV, or MIDI).');
      return;
    }

    setIsLoading(true);
    setError('');
    setResult(null);

    try {
      const data = await processAudio(file, file.name);
      if (progressIntervalRef.current) {
        clearInterval(progressIntervalRef.current);
        progressIntervalRef.current = null;
      }
      const totalSeconds = Math.floor((Date.now() - startTimeRef.current) / 1000);
      setCompletedInSeconds(totalSeconds);
      setProgressPercent(100);
      setCurrentStepIndex(PIPELINE_STEPS.length - 1);
      setResult(data);
    } catch (err) {
      const msg = err.response?.data?.detail || err.message || 'Processing failed. Is the backend running?';
      setError(msg);
    } finally {
      setIsLoading(false);
    }
  };

  const handleDownloadPDF = () => {
    if (!result?.sheet_pdf_base64) {
      alert('No PDF available for this result.');
      return;
    }
    const bin = atob(result.sheet_pdf_base64);
    const arr = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i);
    const blob = new Blob([arr], { type: 'application/pdf' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'sheet_music.pdf';
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleDownloadDOC = () => {
    if (!result?.sheet_docx_base64) {
      alert('No Word document (musical sheet) available for this result.');
      return;
    }
    const bin = atob(result.sheet_docx_base64);
    const arr = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i);
    const blob = new Blob([arr], { type: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'sheet_music.docx';
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleDownloadPlayGuideCsv = () => {
    if (!result?.play_guide_csv) return;
    const blob = new Blob([result.play_guide_csv], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'play_guide.csv';
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleDownloadPlayGuideTxt = () => {
    if (!result?.play_guide) return;
    const blob = new Blob([result.play_guide], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'play_guide_learn.txt';
    a.click();
    URL.revokeObjectURL(url);
  };

  const csvData = result?.play_guide_csv ? parseCsv(result.play_guide_csv) : { headers: [], rows: [] };

  return (
    <div className="min-h-screen py-8 px-4 sm:px-6 lg:px-8">
      <div className="max-w-4xl mx-auto">
        <div className="mb-10 animate-fade-in">
          <h1 className="text-2xl font-semibold text-slate-100 mb-2">
            Upload your song
          </h1>
          <p className="text-slate-400 text-sm max-w-xl">
            Upload an MP3, WAV, or MIDI file to get a play guide and sheet music.
          </p>
        </div>

        <InputCard title="Select song file">
          <div className="space-y-5">
            <div>
              <input
                ref={fileInputRef}
                type="file"
                accept=".mp3,.wav,.mid,.midi,audio/mpeg,audio/wav,audio/midi"
                onChange={onFileSelect}
                className="hidden"
              />
              <button
                type="button"
                onClick={() => fileInputRef.current?.click()}
                className="w-full sm:w-auto border border-slate-600 hover:border-slate-500 bg-slate-800/50 hover:bg-slate-700/50 text-slate-200 font-medium py-2.5 px-5 rounded-lg transition-colors text-sm"
              >
                Choose MP3 / WAV / MIDI
              </button>
            </div>

            {file && (
              <div className="flex items-center justify-between gap-4 py-2 border-b border-slate-700/50">
                <p className="text-slate-300 text-sm truncate">Selected: {file.name}</p>
                <button
                  type="button"
                  onClick={clearFile}
                  className="text-slate-500 hover:text-slate-300 text-sm shrink-0"
                >
                  Clear
                </button>
              </div>
            )}

            {error && (
              <div className="text-red-300 text-sm bg-red-900/30 border border-red-800/50 p-3 rounded-lg">
                {error}
              </div>
            )}

            <button
              onClick={handleProcess}
              disabled={isLoading || !file}
              className="w-full bg-accent-500 hover:bg-accent-600 disabled:bg-slate-700 disabled:text-slate-500 text-white font-medium py-3 px-4 rounded-lg transition-colors text-sm"
            >
              {isLoading ? 'Processing…' : 'Get play guide & sheet music'}
            </button>
          </div>
        </InputCard>

        {isLoading && (
          <PipelineProgress
            estimatedTimeText={getEstimatedTimeText(file)}
            progressPercent={progressPercent}
            currentStepIndex={currentStepIndex}
            elapsedSeconds={elapsedSeconds}
            completedInSeconds={completedInSeconds}
          />
        )}

        {result && (
          <div className="space-y-6 mt-8">
            {completedInSeconds != null && (
              <p className="text-center text-accent-400 text-sm font-medium">
                Completed in {Math.floor(completedInSeconds / 60)}m {completedInSeconds % 60}s
              </p>
            )}

            {/* 1. Musical sheet */}
            <OutputCard title="Musical sheet">
              <div className="rounded-lg p-6 bg-slate-800/40 border border-slate-700/50 text-center">
                {result.sheet_image_base64 ? (
                  <>
                    <img
                      src={`data:image/png;base64,${result.sheet_image_base64}`}
                      alt="Musical sheet"
                      className="max-w-full h-auto mx-auto rounded border border-slate-700"
                    />
                    <div className="mt-4 flex flex-wrap gap-3 justify-center">
                      <button
                        onClick={handleDownloadPDF}
                        className="text-sm font-medium text-white bg-accent-500 hover:bg-accent-600 py-2 px-4 rounded-lg transition-colors"
                      >
                        Download PDF
                      </button>
                      {result.sheet_docx_base64 && (
                        <button
                          onClick={handleDownloadDOC}
                          className="text-sm font-medium text-slate-200 bg-slate-600 hover:bg-slate-500 py-2 px-4 rounded-lg transition-colors"
                        >
                          Download DOC (musical sheet)
                        </button>
                      )}
                    </div>
                  </>
                ) : (
                  <>
                    <p className="text-slate-500 text-sm mb-4">No sheet image for this run.</p>
                    <div className="flex flex-wrap gap-3 justify-center">
                      {result.sheet_pdf_base64 && (
                        <button
                          onClick={handleDownloadPDF}
                          className="text-sm font-medium text-white bg-accent-500 hover:bg-accent-600 py-2 px-4 rounded-lg transition-colors"
                        >
                          Download PDF
                        </button>
                      )}
                      {result.sheet_docx_base64 && (
                        <button
                          onClick={handleDownloadDOC}
                          className="text-sm font-medium text-slate-200 bg-slate-600 hover:bg-slate-500 py-2 px-4 rounded-lg transition-colors"
                        >
                          Download DOC (musical sheet)
                        </button>
                      )}
                    </div>
                  </>
                )}
              </div>
            </OutputCard>

            {/* 2. Sheet accuracy */}
            {(result.sheet_accuracy && (result.sheet_accuracy.estimated_accuracy != null || result.sheet_accuracy.message)) && (
              <OutputCard title="Sheet accuracy">
                <div className="rounded-lg p-4 bg-slate-800/40 border border-slate-700/50 space-y-4">
                  {result.sheet_accuracy.estimated_accuracy != null && (
                    <p className="text-slate-300 font-mono text-sm">
                      sheet_accuracy.json (estimated accuracy: {(result.sheet_accuracy.estimated_accuracy * 100).toFixed(1)}%)
                    </p>
                  )}
                  {result.sheet_accuracy.estimated_accuracy != null && (
                    <>
                      <div className="flex items-center gap-4 flex-wrap">
                        <div className="flex-1 min-w-[200px]">
                          <div className="flex justify-between text-xs text-slate-400 mb-1">
                            <span>Estimated accuracy</span>
                            <span className="font-medium text-slate-200">
                              {(result.sheet_accuracy.estimated_accuracy * 100).toFixed(1)}%
                            </span>
                          </div>
                          <div className="h-3 bg-slate-700 rounded-full overflow-hidden">
                            <div
                              className="h-full rounded-full bg-accent-500 transition-all"
                              style={{ width: `${(result.sheet_accuracy.estimated_accuracy * 100).toFixed(1)}%` }}
                            />
                          </div>
                        </div>
                      </div>
                      {(result.sheet_accuracy.note_confidence_avg != null || result.sheet_accuracy.key_confidence != null) && (
                        <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 text-xs">
                          {result.sheet_accuracy.note_confidence_avg != null && (
                            <div className="bg-slate-700/50 rounded px-2 py-1.5">
                              <span className="text-slate-500">Note confidence</span>
                              <p className="text-slate-200 font-medium">{Math.round(result.sheet_accuracy.note_confidence_avg * 100)}%</p>
                            </div>
                          )}
                          {result.sheet_accuracy.diatonic_fraction != null && (
                            <div className="bg-slate-700/50 rounded px-2 py-1.5">
                              <span className="text-slate-500">Key fit</span>
                              <p className="text-slate-200 font-medium">{Math.round(result.sheet_accuracy.diatonic_fraction * 100)}%</p>
                            </div>
                          )}
                          {result.sheet_accuracy.key_confidence != null && (
                            <div className="bg-slate-700/50 rounded px-2 py-1.5">
                              <span className="text-slate-500">Key detection</span>
                              <p className="text-slate-200 font-medium">{Math.round(result.sheet_accuracy.key_confidence * 100)}%</p>
                            </div>
                          )}
                          {result.sheet_accuracy.num_notes != null && (
                            <div className="bg-slate-700/50 rounded px-2 py-1.5">
                              <span className="text-slate-500">Notes detected</span>
                              <p className="text-slate-200 font-medium">{result.sheet_accuracy.num_notes}</p>
                            </div>
                          )}
                        </div>
                      )}
                    </>
                  )}
                  {result.sheet_accuracy.source && (
                    <p className="text-slate-500 text-xs">Source: {result.sheet_accuracy.source}</p>
                  )}
                  {result.sheet_accuracy.message && (
                    <p className="text-slate-500 text-xs border-t border-slate-700 pt-2 mt-2">
                      {result.sheet_accuracy.message}
                    </p>
                  )}
                </div>
              </OutputCard>
            )}

            {/* 3. Play guide (.txt) */}
            {result.play_guide && (
              <OutputCard title="Play guide (.txt)">
                <div className="rounded-lg p-4 bg-slate-800/40 border border-slate-700/50">
                  <div className="flex justify-end mb-3">
                    <button
                      type="button"
                      onClick={handleDownloadPlayGuideTxt}
                      className="text-xs font-medium text-slate-300 hover:text-white bg-slate-700/50 hover:bg-slate-600/50 px-3 py-1.5 rounded"
                    >
                      Download .txt
                    </button>
                  </div>
                  <pre className="text-slate-400 font-mono text-xs leading-relaxed whitespace-pre-wrap max-h-96 overflow-y-auto">
                    {result.play_guide}
                  </pre>
                </div>
              </OutputCard>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default UploadSong;
