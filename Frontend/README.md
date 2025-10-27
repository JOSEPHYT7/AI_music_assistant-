# AI Music Assistant

**End-to-End Musical Notes, Chords, and Music Sheet Generation**

A modern React frontend application that allows users to generate musical compositions from lyrics or voice recordings using AI technology.

## 🎯 Features

- **Lyrics Input**: Transform song lyrics into musical notes and chord progressions
- **Voice Input**: Convert humming or singing into musical notation
- **Sheet Music Generation**: Generate professional sheet music in PDF format
- **Responsive Design**: Modern, mobile-friendly interface
- **Real-time Processing**: Fast AI-powered music generation

## 🛠️ Tech Stack

### Frontend
- **React.js** - Modern UI framework with functional components
- **Tailwind CSS** - Utility-first CSS framework for styling
- **React Router** - Client-side routing
- **HTML5 Audio API** - Voice recording functionality
- **Axios** - HTTP client for API calls

### Backend Integration (Placeholder)
- **PyTorch** - Deep learning framework
- **Whisper ASR** - Speech recognition
- **Music21** - Music analysis and generation
- **FastAPI** - REST API framework

## 🚀 Getting Started

### Prerequisites
- Node.js (v14 or higher)
- npm or yarn

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd ai-music-assistant
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm start
```

4. Open [http://localhost:3000](http://localhost:3000) to view it in the browser.

## 📁 Project Structure

```
src/
├── components/          # Reusable UI components
│   ├── Navbar.js       # Navigation component
│   ├── Footer.js       # Footer component
│   ├── Loader.js       # Loading animation
│   ├── InputCard.js    # Input container component
│   ├── OutputCard.js   # Output container component
│   └── WaveformAnimation.js # Voice recording animation
├── pages/              # Page components
│   ├── Home.js         # Landing page
│   ├── LyricsInput.js  # Lyrics input page
│   ├── VoiceInput.js   # Voice input page
│   └── About.js        # About page
├── App.js              # Main app component with routing
├── index.js            # App entry point
└── index.css           # Global styles and Tailwind imports
```

## 🎨 Design Features

- **Glass Effect**: Modern glassmorphism design with backdrop blur
- **Gradient Backgrounds**: Beautiful blue-purple gradient theme
- **Responsive Layout**: Mobile-first design approach
- **Smooth Animations**: CSS animations and transitions
- **Interactive Elements**: Hover effects and loading states

## 🔧 API Integration

The application is designed to integrate with a backend API with the following endpoints:

- `POST /api/generateFromLyrics` - Generate music from lyrics
- `POST /api/generateFromVoice` - Generate music from voice recording

### Expected API Response Format:
```json
{
  "notes": "C4 D4 E4 F4 G4 A4 B4 C5",
  "chords": "C - Am - F - G",
  "sheetUrl": "/path/to/sheet/music"
}
```

## 📱 Pages

1. **Home Page**: Project overview and navigation to input methods
2. **Lyrics Input**: Text-based music generation
3. **Voice Input**: Voice recording and music generation
4. **About**: Project information and technologies used

## 🎵 Usage

1. **Lyrics Input**:
   - Navigate to "Lyrics Input" page
   - Enter your song lyrics in the text area
   - Click "Generate Musical Notes"
   - View generated notes, chords, and sheet music
   - Download PDF if available

2. **Voice Input**:
   - Navigate to "Voice Input" page
   - Click "Start Recording" and allow microphone access
   - Hum or sing your melody
   - Click "Stop Recording" when finished
   - Click "Generate Musical Notes"
   - View and download results

## 🔮 Future Enhancements

- Multiple instrument support
- Customizable music styles and genres
- Audio playback functionality
- Cloud storage integration
- Advanced music theory analysis
- Collaborative features

## 📄 License

This project is developed as a major project for Computer Science Engineering.

## 👥 Team

- **Developers**: Computer Science Engineering Students
- **Guide**: Faculty Supervisor

---

Built with ❤️ using React and modern web technologies.
