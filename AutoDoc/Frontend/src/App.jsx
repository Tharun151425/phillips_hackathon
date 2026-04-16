import { useState } from "react";
import { BrowserRouter as Router, Routes, Route } from "react-router-dom";
import "./App.css";
import { Navbar } from "./components/shared/Navbar";

import { GeneratePage } from "./pages/GeneratePage";
import { AboutPage } from "./pages/AboutPage";
import { ContactPage } from "./pages/ContactPage";
import HomePage from "./pages/HomePage";
import { A2APage } from "./pages/A2APage";

function App() {
  const [darkMode, setDarkMode] = useState(true);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  return (
    <Router>
      <div className={`min-h-screen ${darkMode ? "bg-black" : "bg-white"}`}>
        <Navbar
          darkMode={darkMode}
          setDarkMode={setDarkMode}
          mobileMenuOpen={mobileMenuOpen}
          setMobileMenuOpen={setMobileMenuOpen}
        />
        <Routes>
          <Route path="/" element={<HomePage darkMode={darkMode} />} />
          <Route
            path="/generate"
            element={<GeneratePage darkMode={darkMode} />}
          />
          <Route path="/a2a" element={<A2APage darkMode={darkMode} />} />
          <Route path="/about" element={<AboutPage darkMode={darkMode} />} />
          <Route
            path="/contact"
            element={<ContactPage darkMode={darkMode} />}
          />
        </Routes>
      </div>
    </Router>
  );
}

export default App;

