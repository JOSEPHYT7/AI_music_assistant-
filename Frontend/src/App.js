import React from 'react';
import {
  createBrowserRouter,
  createRoutesFromElements,
  Route,
  RouterProvider,
  Outlet,
} from 'react-router-dom';
import Navbar from './components/Navbar';
import Footer from './components/Footer';
import KeyboardBackground from './components/KeyboardBackground';
import Home from './pages/Home';
import UploadSong from './pages/UploadSong';
import LyricsToNotes from './pages/LyricsToNotes';
import About from './pages/About';

function Layout() {
  return (
    <div className="min-h-screen flex flex-col relative">
      <KeyboardBackground />
      <Navbar />
      <main className="flex-1 relative z-10 pb-20">
        <Outlet />
      </main>
      <Footer />
    </div>
  );
}

const router = createBrowserRouter(
  createRoutesFromElements(
    <Route path="/" element={<Layout />}>
      <Route index element={<Home />} />
      <Route path="upload" element={<UploadSong />} />
      <Route path="lyrics-to-notes" element={<LyricsToNotes />} />
      <Route path="about" element={<About />} />
    </Route>
  ),
  {
    future: {
      v7_startTransition: true,
      v7_relativeSplatPath: true,
    },
  }
);

function App() {
  return <RouterProvider router={router} />;
}

export default App;
