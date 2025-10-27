const express = require('express');
const cors = require('cors');
const multer = require('multer');
const { v4: uuidv4 } = require('uuid');
const path = require('path');
const fs = require('fs');

const app = express();
const PORT = 8000;

// Middleware
app.use(cors({
  origin: ['http://localhost:3000', 'http://127.0.0.1:3000'],
  credentials: true
}));
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

// File upload configuration
const storage = multer.diskStorage({
  destination: (req, file, cb) => {
    const uploadDir = './uploads/audio';
    if (!fs.existsSync(uploadDir)) {
      fs.mkdirSync(uploadDir, { recursive: true });
    }
    cb(null, uploadDir);
  },
  filename: (req, file, cb) => {
    const uniqueName = `${uuidv4()}-${file.originalname}`;
    cb(null, uniqueName);
  }
});

const upload = multer({ 
  storage: storage,
  limits: { fileSize: 10 * 1024 * 1024 } // 10MB limit
});

// In-memory storage for demo
const sessions = new Map();
const results = new Map();

// Routes
app.get('/', (req, res) => {
  res.json({
    message: 'AI Music Assistant API - Node.js Version',
    version: '1.0.0',
    docs: '/docs',
    health: '/api/health'
  });
});

app.get('/api/health', (req, res) => {
  res.json({
    status: 'healthy',
    timestamp: new Date().toISOString(),
    version: '1.0.0',
    sessions: sessions.size,
    results: results.size
  });
});

app.get('/api/status', (req, res) => {
  res.json({
    status: 'operational',
    timestamp: new Date().toISOString(),
    sessions: sessions.size,
    results: results.size,
    uptime: process.uptime()
  });
});

// Lyrics processing endpoint
app.post('/api/generateFromLyrics', (req, res) => {
  const { lyrics } = req.body;
  
  if (!lyrics || !lyrics.trim()) {
    return res.status(400).json({ error: 'Lyrics cannot be empty' });
  }

  const sessionId = uuidv4();
  
  // Create session
  sessions.set(sessionId, {
    session_id: sessionId,
    session_type: 'lyrics',
    status: 'processing',
    created_at: new Date().toISOString()
  });

  // Simulate processing delay
  setTimeout(() => {
    // Generate mock results based on lyrics
    const mockNotes = generateMockNotes(lyrics);
    const mockChords = generateMockChords(lyrics);
    
    // Store results
    results.set(sessionId, {
      session_id: sessionId,
      notes: mockNotes,
      chords: mockChords,
      key: 'C',
      tempo: 120,
      status: 'completed',
      created_at: new Date().toISOString()
    });

    // Update session
    const session = sessions.get(sessionId);
    session.status = 'completed';
    sessions.set(sessionId, session);
  }, 2000); // 2 second delay

  res.json({
    session_id: sessionId,
    status: 'processing',
    message: 'Lyrics processing started'
  });
});

// Voice processing endpoint
app.post('/api/generateFromVoice', upload.single('audio'), (req, res) => {
  if (!req.file) {
    return res.status(400).json({ error: 'No audio file provided' });
  }

  const sessionId = uuidv4();
  
  // Create session
  sessions.set(sessionId, {
    session_id: sessionId,
    session_type: 'voice',
    status: 'processing',
    created_at: new Date().toISOString(),
    audio_file: req.file.filename
  });

  // Simulate processing delay
  setTimeout(() => {
    // Generate mock results
    const mockNotes = generateMockVoiceNotes();
    const mockChords = generateMockVoiceChords();
    
    // Store results
    results.set(sessionId, {
      session_id: sessionId,
      notes: mockNotes,
      chords: mockChords,
      key: 'G',
      tempo: 140,
      confidence: 0.85,
      status: 'completed',
      created_at: new Date().toISOString()
    });

    // Update session
    const session = sessions.get(sessionId);
    session.status = 'completed';
    sessions.set(sessionId, session);
  }, 3000); // 3 second delay

  res.json({
    session_id: sessionId,
    status: 'processing',
    message: 'Voice processing started'
  });
});

// Get lyrics result
app.get('/api/lyrics/:sessionId', (req, res) => {
  const { sessionId } = req.params;
  
  if (!results.has(sessionId)) {
    return res.status(404).json({ error: 'Session not found' });
  }

  const result = results.get(sessionId);
  res.json({
    session_id: sessionId,
    status: result.status,
    notes: result.notes,
    chords: result.chords,
    key: result.key,
    tempo: result.tempo,
    created_at: result.created_at
  });
});

// Get voice result
app.get('/api/voice/:sessionId', (req, res) => {
  const { sessionId } = req.params;
  
  if (!results.has(sessionId)) {
    return res.status(404).json({ error: 'Session not found' });
  }

  const result = results.get(sessionId);
  res.json({
    session_id: sessionId,
    status: result.status,
    notes: result.notes,
    chords: result.chords,
    key: result.key,
    tempo: result.tempo,
    confidence: result.confidence,
    created_at: result.created_at
  });
});

// Helper functions for mock data generation
function generateMockNotes(lyrics) {
  const words = lyrics.split(' ').length;
  const baseNotes = ['C4', 'D4', 'E4', 'F4', 'G4', 'A4', 'B4', 'C5'];
  const notes = [];
  
  for (let i = 0; i < Math.min(words, 8); i++) {
    notes.push(baseNotes[i % baseNotes.length]);
  }
  
  return notes.join(' ');
}

function generateMockChords(lyrics) {
  const chordProgressions = [
    ['C', 'Am', 'F', 'G'],
    ['G', 'Em', 'C', 'D'],
    ['D', 'Bm', 'G', 'A'],
    ['F', 'Dm', 'Bb', 'C']
  ];
  
  const randomProgression = chordProgressions[Math.floor(Math.random() * chordProgressions.length)];
  return randomProgression.join(' - ');
}

function generateMockVoiceNotes() {
  const voiceNotes = ['G4', 'A4', 'B4', 'C5', 'D5', 'C5', 'B4', 'A4', 'G4'];
  return voiceNotes.join(' ');
}

function generateMockVoiceChords() {
  return 'G - C - D - G';
}

// Start server
app.listen(PORT, '0.0.0.0', () => {
  console.log('🎵 AI Music Assistant Backend (Node.js)');
  console.log('=====================================');
  console.log(`🚀 Server running on http://localhost:${PORT}`);
  console.log(`📖 API Documentation: http://localhost:${PORT}/docs`);
  console.log(`❤️  Health Check: http://localhost:${PORT}/api/health`);
  console.log('🛑 Press Ctrl+C to stop');
});

// Graceful shutdown
process.on('SIGINT', () => {
  console.log('\n👋 Shutting down server...');
  process.exit(0);
});
