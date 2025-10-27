import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Navbar from './components/Navbar';
import Footer from './components/Footer';
import KeyboardBackground from './components/KeyboardBackground';
import Home from './pages/Home';
import LyricsInput from './pages/LyricsInput';
import VoiceInput from './pages/VoiceInput';
import About from './pages/About';

function App() {
  return (
    <Router>
      <div className="min-h-screen flex flex-col relative">
        <KeyboardBackground />
        <Navbar />
        <main className="flex-1 relative z-10 pb-20">
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/lyrics" element={<LyricsInput />} />
            <Route path="/voice" element={<VoiceInput />} />
            <Route path="/about" element={<About />} />
          </Routes>
        </main>
        <Footer />
      </div>
    </Router>
  );
}

export default App;
