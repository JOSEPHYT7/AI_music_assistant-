import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 600000, // 10 min — CREPE + full pipeline can take several minutes
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * Process a song file (MP3, WAV, or MIDI). Returns play guide (learn + CSV), sheet music, notes, chords, key.
 */
export const processAudio = async (file, filename = 'song.mp3') => {
  const formData = new FormData();
  const name = file instanceof File ? file.name : filename;
  formData.append('audio', file, name);

  const response = await api.post('/api/process-audio', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};

/**
 * Health check for the backend.
 */
export const checkHealth = async () => {
  const response = await api.get('/api/health');
  return response.data;
};

/**
 * Lyrics to notes: send song lyrics, get back per-line musical notes and chords
 * plus keyboard image. Body: { lyrics: string }. Returns { lines: [{ lyric, notes, chords }], keyboard_image_base64 }.
 */
export const lyricsToNotes = async (lyrics) => {
  const response = await api.post('/api/lyrics-to-notes', { lyrics });
  return response.data;
};

export default api;
