import axios from 'axios';

// Base API configuration
const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000, // 30 seconds timeout
  headers: {
    'Content-Type': 'application/json',
  },
});

// API endpoints
export const generateFromLyrics = async (lyrics) => {
  try {
    const response = await api.post('/api/generateFromLyrics', {
      lyrics: lyrics.trim()
    });
    return response.data;
  } catch (error) {
    console.error('Error generating from lyrics:', error);
    throw error;
  }
};

export const generateFromVoice = async (audioBlob) => {
  try {
    const formData = new FormData();
    formData.append('audio', audioBlob, 'recording.wav');

    const response = await api.post('/api/generateFromVoice', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  } catch (error) {
    console.error('Error generating from voice:', error);
    throw error;
  }
};

// Get lyrics processing result
export const getLyricsResult = async (sessionId) => {
  try {
    const response = await api.get(`/api/lyrics/${sessionId}`);
    return response.data;
  } catch (error) {
    console.error('Error getting lyrics result:', error);
    throw error;
  }
};

// Get voice processing result
export const getVoiceResult = async (sessionId) => {
  try {
    const response = await api.get(`/api/voice/${sessionId}`);
    return response.data;
  } catch (error) {
    console.error('Error getting voice result:', error);
    throw error;
  }
};

// Health check
export const checkHealth = async () => {
  try {
    const response = await api.get('/api/health');
    return response.data;
  } catch (error) {
    console.error('Health check failed:', error);
    throw error;
  }
};

// Mock data for development/demo purposes (fallback)
export const getMockLyricsResult = () => {
  return new Promise((resolve) => {
    setTimeout(() => {
      resolve({
        notes: "C4 D4 E4 F4 G4 A4 B4 C5",
        chords: "C - Am - F - G",
        sheetUrl: "/placeholder-sheet.png"
      });
    }, 3000);
  });
};

export const getMockVoiceResult = () => {
  return new Promise((resolve) => {
    setTimeout(() => {
      resolve({
        notes: "G4 A4 B4 C5 D5 C5 B4 A4 G4",
        chords: "G - C - D - G",
        sheetUrl: "/placeholder-sheet.png"
      });
    }, 4000);
  });
};

export default api;
