import React, { useState } from "react";
import { Mail, Github, Sparkles, Send } from "lucide-react";

export function ContactPage({ darkMode }) {
  const [contactForm, setContactForm] = useState({
    name: "",
    email: "",
    message: "",
  });

  const handleContactSubmit = (e) => {
    e.preventDefault();
    alert("Message sent! We will get back to you soon.");
    setContactForm({ name: "", email: "", message: "" });
  };

  return (
    <div className="min-h-screen py-20">
      <div className="max-w-2xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-12">
          <h2
            className={`text-4xl font-bold mb-4 ${
              darkMode ? "text-white" : "text-gray-900"
            }`}
          >
            Get In Touch
          </h2>
          <p
            className={`text-lg ${
              darkMode ? "text-gray-400" : "text-gray-600"
            }`}
          >
            Have questions or feedback? We'd love to hear from you!
          </p>
        </div>

        <div
          className={`rounded-2xl p-8 ${
            darkMode
              ? "bg-gray-900/50 border border-cyan-500/20"
              : "bg-white border border-gray-200"
          } shadow-2xl`}
        >
          <form onSubmit={handleContactSubmit} className="space-y-6">
            <div>
              <label
                className={`block text-sm font-semibold mb-2 ${
                  darkMode ? "text-gray-300" : "text-gray-700"
                }`}
              >
                Name
              </label>
              <input
                type="text"
                value={contactForm.name}
                onChange={(e) =>
                  setContactForm({ ...contactForm, name: e.target.value })
                }
                required
                className={`w-full px-4 py-3 rounded-lg outline-none transition-all ${
                  darkMode
                    ? "bg-gray-900 border border-cyan-500/30 focus:border-cyan-500 text-white placeholder-gray-500"
                    : "bg-gray-50 border border-gray-300 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                }`}
                placeholder="Your name"
              />
            </div>

            <div>
              <label
                className={`block text-sm font-semibold mb-2 ${
                  darkMode ? "text-gray-300" : "text-gray-700"
                }`}
              >
                Email
              </label>
              <input
                type="email"
                value={contactForm.email}
                onChange={(e) =>
                  setContactForm({ ...contactForm, email: e.target.value })
                }
                required
                className={`w-full px-4 py-3 rounded-lg outline-none transition-all ${
                  darkMode
                    ? "bg-gray-900 border border-cyan-500/30 focus:border-cyan-500 text-white placeholder-gray-500"
                    : "bg-gray-50 border border-gray-300 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                }`}
                placeholder="your@email.com"
              />
            </div>

            <div>
              <label
                className={`block text-sm font-semibold mb-2 ${
                  darkMode ? "text-gray-300" : "text-gray-700"
                }`}
              >
                Message
              </label>
              <textarea
                value={contactForm.message}
                onChange={(e) =>
                  setContactForm({ ...contactForm, message: e.target.value })
                }
                required
                rows="5"
                className={`w-full px-4 py-3 rounded-lg outline-none transition-all resize-none ${
                  darkMode
                    ? "bg-gray-900 border border-cyan-500/30 focus:border-cyan-500 text-white placeholder-gray-500"
                    : "bg-gray-50 border border-gray-300 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                }`}
                placeholder="Your message..."
              />
            </div>

            <button
              type="submit"
              className="w-full px-6 py-3 bg-gradient-to-r from-cyan-500 to-blue-600 text-white rounded-lg font-semibold hover:from-cyan-600 hover:to-blue-700 transition-all transform hover:scale-105 shadow-lg shadow-cyan-500/30 flex items-center justify-center space-x-2"
            >
              <Send className="w-5 h-5" />
              <span>Send Message</span>
            </button>
          </form>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-12">
          <div className="text-center">
            <Mail className="w-8 h-8 mx-auto mb-2 text-cyan-400" />
            <h4
              className={`font-semibold mb-1 ${
                darkMode ? "text-white" : "text-gray-900"
              }`}
            >
              Email
            </h4>
            <p
              className={`text-sm ${
                darkMode ? "text-gray-400" : "text-gray-600"
              }`}
            >
              contact@autodoc.com
            </p>
          </div>
          <div className="text-center">
            <Github className="w-8 h-8 mx-auto mb-2 text-cyan-400" />
            <h4
              className={`font-semibold mb-1 ${
                darkMode ? "text-white" : "text-gray-900"
              }`}
            >
              GitHub
            </h4>
            <p
              className={`text-sm ${
                darkMode ? "text-gray-400" : "text-gray-600"
              }`}
            >
              /autodoc
            </p>
          </div>
          <div className="text-center">
            <Sparkles className="w-8 h-8 mx-auto mb-2 text-cyan-400" />
            <h4
              className={`font-semibold mb-1 ${
                darkMode ? "text-white" : "text-gray-900"
              }`}
            >
              Twitter
            </h4>
            <p
              className={`text-sm ${
                darkMode ? "text-gray-400" : "text-gray-600"
              }`}
            >
              @autodoc_ai
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
