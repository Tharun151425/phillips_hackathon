import React from "react";
import { Sparkles, Shield, CheckCircle } from "lucide-react";

export function AboutPage({ darkMode }) {
  return (
    <div className="min-h-screen py-20">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="mb-12">
          <h2
            className={`text-4xl font-bold mb-6 ${
              darkMode ? "text-white" : "text-gray-900"
            }`}
          >
            About AutoDoc
          </h2>
          <p
            className={`text-lg leading-relaxed ${
              darkMode ? "text-gray-300" : "text-gray-700"
            }`}
          >
            AutoDoc is an AI-powered documentation generator designed to save
            developers time and effort. We understand that writing comprehensive
            README files is often tedious and time-consuming. Our mission is to
            empower developers by automating the documentation process while
            maintaining quality and professionalism.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-8 mb-12">
          <div
            className={`p-8 rounded-2xl ${
              darkMode
                ? "bg-gray-900/50 border border-cyan-500/20"
                : "bg-white border border-gray-200"
            } shadow-lg`}
          >
            <h3
              className={`text-2xl font-bold mb-4 flex items-center ${
                darkMode ? "text-white" : "text-gray-900"
              }`}
            >
              <Sparkles className="w-6 h-6 mr-3 text-cyan-400" />
              Our Vision
            </h3>
            <p className={darkMode ? "text-gray-400" : "text-gray-600"}>
              To revolutionize how developers document their projects by
              leveraging artificial intelligence to create beautiful,
              comprehensive, and professional README files automatically.
            </p>
          </div>

          <div
            className={`p-8 rounded-2xl ${
              darkMode
                ? "bg-gray-900/50 border border-cyan-500/20"
                : "bg-white border border-gray-200"
            } shadow-lg`}
          >
            <h3
              className={`text-2xl font-bold mb-4 flex items-center ${
                darkMode ? "text-white" : "text-gray-900"
              }`}
            >
              <Shield className="w-6 h-6 mr-3 text-green-400" />
              Our Mission
            </h3>
            <p className={darkMode ? "text-gray-400" : "text-gray-600"}>
              To empower open-source developers and enterprises with tools that
              streamline documentation, improve project visibility, and enhance
              collaboration across the developer community.
            </p>
          </div>
        </div>

        <div
          className={`rounded-2xl p-8 ${
            darkMode
              ? "bg-gray-900/50 border border-cyan-500/20"
              : "bg-white border border-gray-200"
          } shadow-lg`}
        >
          <h3
            className={`text-2xl font-bold mb-6 ${
              darkMode ? "text-white" : "text-gray-900"
            }`}
          >
            Why AutoDoc?
          </h3>
          <ul className="space-y-4">
            {[
              "Saves hours of manual documentation writing",
              "Ensures consistent formatting across all projects",
              "Analyzes your codebase for accurate information",
              "Generates professional-grade README files",
              "Fully customizable with intuitive editor",
              "Export to multiple formats",
            ].map((item, idx) => (
              <li key={idx} className="flex items-start">
                <CheckCircle className="w-5 h-5 mr-3 mt-1 text-green-500 shrink-0" />
                <span className={darkMode ? "text-gray-300" : "text-gray-700"}>
                  {item}
                </span>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}
