import React from "react";
import { FileText, Menu, X, Moon, Sun, Bot } from "lucide-react";
import { Link } from "react-router-dom";

export function Navbar({
  darkMode,
  setDarkMode,
  mobileMenuOpen,
  setMobileMenuOpen,
}) {
  return (
    <nav
      className={`${
        darkMode
          ? "bg-black/80 border-cyan-500/20"
          : "bg-white/80 border-gray-200"
      } backdrop-blur-md border-b sticky top-0 z-50 transition-colors`}
    >
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          <Link to="/" className="flex items-center space-x-3 cursor-pointer">
            <div className="bg-gradient-to-br from-cyan-500 to-blue-600 p-2 rounded-lg shadow-lg transform hover:scale-105 transition-transform">
              <FileText className="w-6 h-6 text-white" />
            </div>
            <h1 className="text-2xl font-bold bg-gradient-to-r from-cyan-400 to-blue-500 bg-clip-text text-transparent">
              AutoDoc
            </h1>
          </Link>

          <div className="hidden md:flex items-center space-x-8">
            <Link
              to="/"
              className={`capitalize font-medium transition-colors ${
                darkMode
                  ? "text-gray-300 hover:text-cyan-400"
                  : "text-gray-600 hover:text-blue-600"
              }`}
            >
              Home
            </Link>
            <Link
              to="/generate"
              className={`capitalize font-medium transition-colors ${
                darkMode
                  ? "text-gray-300 hover:text-cyan-400"
                  : "text-gray-600 hover:text-blue-600"
              }`}
            >
              Generate
            </Link>
            <Link
              to="/a2a"
              className={`capitalize font-medium transition-colors flex items-center gap-1 ${
                darkMode
                  ? "text-gray-300 hover:text-cyan-400"
                  : "text-gray-600 hover:text-blue-600"
              }`}
            >
              <Bot className="w-4 h-4" /> A2A
            </Link>
            <Link
              to="/about"
              className={`capitalize font-medium transition-colors ${
                darkMode
                  ? "text-gray-300 hover:text-cyan-400"
                  : "text-gray-600 hover:text-blue-600"
              }`}
            >
              About
            </Link>
            <Link
              to="/contact"
              className={`capitalize font-medium transition-colors ${
                darkMode
                  ? "text-gray-300 hover:text-cyan-400"
                  : "text-gray-600 hover:text-blue-600"
              }`}
            >
              Contact
            </Link>
            <button
              onClick={() => setDarkMode(!darkMode)}
              className={`p-2 rounded-lg transition-colors ${
                darkMode
                  ? "bg-gray-800 text-cyan-400 hover:bg-gray-700"
                  : "bg-gray-100 text-gray-700 hover:bg-gray-200"
              }`}
            >
              {darkMode ? (
                <Sun className="w-5 h-5" />
              ) : (
                <Moon className="w-5 h-5" />
              )}
            </button>
          </div>

          <div className="md:hidden flex items-center space-x-2">
            <button
              onClick={() => setDarkMode(!darkMode)}
              className={`p-2 rounded-lg transition-colors ${
                darkMode
                  ? "bg-gray-800 text-cyan-400"
                  : "bg-gray-100 text-gray-700"
              }`}
            >
              {darkMode ? (
                <Sun className="w-5 h-5" />
              ) : (
                <Moon className="w-5 h-5" />
              )}
            </button>
            <button
              onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
              className={`p-2 ${darkMode ? "text-gray-300" : "text-gray-700"}`}
            >
              {mobileMenuOpen ? (
                <X className="w-6 h-6" />
              ) : (
                <Menu className="w-6 h-6" />
              )}
            </button>
          </div>
        </div>

        {mobileMenuOpen && (
          <div
            className={`md:hidden py-4 ${
              darkMode
                ? "border-t border-cyan-500/20"
                : "border-t border-gray-200"
            }`}
          >
            <Link
              to="/"
              onClick={() => setMobileMenuOpen(false)}
              className={`block w-full text-left px-4 py-2 capitalize font-medium transition-colors ${
                darkMode
                  ? "text-gray-300 hover:text-cyan-400 hover:bg-gray-800/50"
                  : "text-gray-600 hover:text-blue-600 hover:bg-gray-50"
              }`}
            >
              Home
            </Link>
            <Link
              to="/generate"
              onClick={() => setMobileMenuOpen(false)}
              className={`block w-full text-left px-4 py-2 capitalize font-medium transition-colors ${
                darkMode
                  ? "text-gray-300 hover:text-cyan-400 hover:bg-gray-800/50"
                  : "text-gray-600 hover:text-blue-600 hover:bg-gray-50"
              }`}
            >
              Generate
            </Link>
            <Link
              to="/a2a"
              onClick={() => setMobileMenuOpen(false)}
              className={`block w-full text-left px-4 py-2 capitalize font-medium transition-colors ${
                darkMode
                  ? "text-gray-300 hover:text-cyan-400 hover:bg-gray-800/50"
                  : "text-gray-600 hover:text-blue-600 hover:bg-gray-50"
              }`}
            >
              A2A
            </Link>
            <Link
              to="/about"
              onClick={() => setMobileMenuOpen(false)}
              className={`block w-full text-left px-4 py-2 capitalize font-medium transition-colors ${
                darkMode
                  ? "text-gray-300 hover:text-cyan-400 hover:bg-gray-800/50"
                  : "text-gray-600 hover:text-blue-600 hover:bg-gray-50"
              }`}
            >
              About
            </Link>
            <Link
              to="/contact"
              onClick={() => setMobileMenuOpen(false)}
              className={`block w-full text-left px-4 py-2 capitalize font-medium transition-colors ${
                darkMode
                  ? "text-gray-300 hover:text-cyan-400 hover:bg-gray-800/50"
                  : "text-gray-600 hover:text-blue-600 hover:bg-gray-50"
              }`}
            >
              Contact
            </Link>
          </div>
        )}
      </div>
    </nav>
  );
}
