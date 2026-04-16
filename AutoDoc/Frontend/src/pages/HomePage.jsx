import React from "react";
import {
  Zap,
  Shield,
  Edit3,
  Code,
  Activity,
  Clock,
  Sparkles,
  ArrowRight,
  CheckCircle,
} from "lucide-react";
import { MacbookScrollDemo } from "@/components/MacbookScrollDemo";
import { useNavigate } from "react-router-dom";

const HomePage = ({ darkMode }) => {
  const navigate = useNavigate();

  const features = [
    {
      icon: Zap,
      title: "Lightning Fast",
      description:
        "Generate comprehensive READMEs in seconds with AI-powered analysis.",
    },
    {
      icon: Shield,
      title: "Best Practices",
      description:
        "Follow industry-standard documentation patterns and formatting.",
    },
    {
      icon: Edit3,
      title: "Fully Editable",
      description: "Live markdown editor with instant preview capabilities.",
    },
    {
      icon: Code,
      title: "Smart Analysis",
      description:
        "Auto-detect languages, dependencies, and project structure.",
    },
    {
      icon: Activity,
      title: "Repo Analytics",
      description: "Visual insights with charts, stats, and contribution data.",
    },
    {
      icon: Clock,
      title: "Save Time",
      description: "Focus on coding while we handle the documentation.",
    },
  ];

  const steps = [
    {
      step: "01",
      title: "Paste GitHub URL",
      description: "Simply paste your repository URL and we'll analyze it.",
    },
    {
      step: "02",
      title: "AI Generates README",
      description: "Our AI creates professional documentation automatically.",
    },
    {
      step: "03",
      title: "Customize & Download",
      description: "Edit, preview, and download your perfect README.",
    },
  ];

  return (
    <div className={`min-h-screen ${darkMode ? "bg-black" : "bg-white"}`}>
      {/* Hero Section */}
      <section
        className={`relative overflow-hidden py-16 lg:py-24 ${
          darkMode ? "" : "bg-gradient-to-br from-blue-50 to-indigo-50"
        }`}
      >
        <div
          className={`absolute inset-0 ${
            darkMode
              ? "bg-gradient-to-br from-cyan-500/5 via-transparent to-purple-500/5"
              : "bg-none"
          }`}
        />

        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 relative">
          <div className="text-center max-w-4xl mx-auto">
            {/* Badge */}
            <div
              className={`inline-flex items-center space-x-2 rounded-full px-4 py-2 mb-6 ${
                darkMode
                  ? "bg-cyan-500/10 border border-cyan-500/30"
                  : "bg-blue-100 border border-blue-200"
              }`}
            >
              <Sparkles
                className={`w-4 h-4 ${
                  darkMode ? "text-cyan-400" : "text-blue-600"
                }`}
              />
              <span
                className={`text-sm font-medium ${
                  darkMode ? "text-cyan-300" : "text-blue-700"
                }`}
              >
                AI-Powered Documentation Generator
              </span>
            </div>

            {/* Main Heading */}
            <h1
              className={`text-5xl md:text-6xl lg:text-7xl font-bold mb-6 leading-tight ${
                darkMode ? "text-white" : "text-gray-900"
              }`}
            >
              Transform Your Code Into{" "}
              <span
                className={`bg-gradient-to-r ${
                  darkMode
                    ? "from-cyan-400 via-blue-500 to-purple-500"
                    : "from-blue-600 via-blue-500 to-purple-600"
                } bg-clip-text text-transparent`}
              >
                Beautiful Docs
              </span>
            </h1>

            {/* Subtitle */}
            <p
              className={`text-lg md:text-xl mb-10 max-w-2xl mx-auto ${
                darkMode ? "text-gray-400" : "text-gray-600"
              }`}
            >
              AutoDoc uses AI to analyze your GitHub repositories and generate
              professional, comprehensive README files in seconds. No more
              documentation headaches.
            </p>

            {/* CTA Buttons */}
            <div className="flex flex-col sm:flex-row items-center justify-center gap-4 mb-12">
              <button
                onClick={() => navigate("/generate")}
                className={`group px-8 py-4 rounded-xl font-semibold transition-all duration-300 transform hover:scale-105 flex items-center space-x-2 ${
                  darkMode
                    ? "bg-gradient-to-r from-cyan-500 to-blue-600 text-white shadow-lg shadow-cyan-500/50 hover:from-cyan-600 hover:to-blue-700 hover:shadow-xl"
                    : "bg-gradient-to-r from-blue-600 to-purple-600 text-white shadow-lg shadow-blue-500/30 hover:from-blue-700 hover:to-purple-700 hover:shadow-xl"
                }`}
              >
                <span>Start Generating Free</span>
                <ArrowRight className="w-5 h-5 group-hover:translate-x-1 transition-transform duration-300" />
              </button>
              <button
                onClick={() => navigate("/about")}
                className={`px-8 py-4 rounded-xl font-semibold transition-all duration-300 transform hover:scale-105 ${
                  darkMode
                    ? "bg-gray-900 border border-gray-700 text-gray-300 hover:bg-gray-800"
                    : "bg-white border border-gray-300 text-gray-900 hover:bg-gray-50 shadow-md hover:shadow-lg"
                }`}
              >
                Learn More
              </button>
            </div>

            {/* Trust Indicators */}
            <div
              className={`grid grid-cols-3 gap-6 pt-8 border-t ${
                darkMode ? "border-gray-800" : "border-gray-200"
              }`}
            >
              <div className="text-center">
                <div
                  className={`text-3xl font-bold mb-2 ${
                    darkMode ? "text-cyan-400" : "text-blue-600"
                  }`}
                >
                  1K+
                </div>
                <p
                  className={`text-sm ${
                    darkMode ? "text-gray-400" : "text-gray-600"
                  }`}
                >
                  READMEs Generated
                </p>
              </div>
              <div className="text-center">
                <div
                  className={`text-3xl font-bold mb-2 ${
                    darkMode ? "text-cyan-400" : "text-blue-600"
                  }`}
                >
                  50+
                </div>
                <p
                  className={`text-sm ${
                    darkMode ? "text-gray-400" : "text-gray-600"
                  }`}
                >
                  Developers
                </p>
              </div>
              <div className="text-center">
                <div
                  className={`text-3xl font-bold mb-2 ${
                    darkMode ? "text-cyan-400" : "text-blue-600"
                  }`}
                >
                  99%
                </div>
                <p
                  className={`text-sm ${
                    darkMode ? "text-gray-400" : "text-gray-600"
                  }`}
                >
                  Satisfaction
                </p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* MacBook Demo Section - Fixed z-index and overflow */}
      <section
        className={`relative py-0 ${darkMode ? "bg-black" : "bg-white"}`}
      >
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="relative z-10">
            <MacbookScrollDemo />
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section
        className={`relative z-20 py-20 lg:py-28 ${
          darkMode ? "bg-gray-950" : "bg-gray-50"
        }`}
      >
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2
              className={`text-4xl md:text-5xl font-bold mb-4 ${
                darkMode ? "text-white" : "text-gray-900"
              }`}
            >
              Powerful Features
            </h2>
            <p
              className={`text-lg ${
                darkMode ? "text-gray-400" : "text-gray-600"
              }`}
            >
              Everything you need for perfect documentation
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
            {features.map((feature, idx) => (
              <div
                key={idx}
                className={`group p-8 rounded-2xl transition-all duration-300 transform hover:scale-105 hover:-translate-y-1 ${
                  darkMode
                    ? "bg-gray-900 border border-cyan-500/20 hover:border-cyan-500/50 hover:bg-gray-900/50"
                    : "bg-white border border-gray-200 hover:border-blue-300 hover:shadow-lg"
                }`}
              >
                <div
                  className={`inline-flex p-3 rounded-xl mb-4 group-hover:scale-110 transition-transform duration-300 ${
                    darkMode ? "bg-cyan-500/10" : "bg-blue-100"
                  }`}
                >
                  <feature.icon
                    className={`w-6 h-6 ${
                      darkMode ? "text-cyan-400" : "text-blue-600"
                    }`}
                  />
                </div>
                <h3
                  className={`text-xl font-bold mb-3 ${
                    darkMode ? "text-white" : "text-gray-900"
                  }`}
                >
                  {feature.title}
                </h3>
                <p className={darkMode ? "text-gray-400" : "text-gray-600"}>
                  {feature.description}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* How It Works Section */}
      <section
        className={`relative z-20 py-20 lg:py-28 ${
          darkMode ? "bg-black" : "bg-white"
        }`}
      >
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2
              className={`text-4xl md:text-5xl font-bold mb-4 ${
                darkMode ? "text-white" : "text-gray-900"
              }`}
            >
              How It Works
            </h2>
            <p
              className={`text-lg ${
                darkMode ? "text-gray-400" : "text-gray-600"
              }`}
            >
              Simple, fast, and powerful
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-12 lg:gap-16">
            {steps.map((item, idx) => (
              <div key={idx} className="relative">
                {/* Step Number */}
                <div
                  className={`text-6xl lg:text-7xl font-bold mb-6 ${
                    darkMode ? "text-gray-800" : "text-gray-100"
                  }`}
                >
                  {item.step}
                </div>

                {/* Step Content */}
                <div>
                  <h3
                    className={`text-2xl font-bold mb-3 ${
                      darkMode ? "text-white" : "text-gray-900"
                    }`}
                  >
                    {item.title}
                  </h3>
                  <p
                    className={`text-lg leading-relaxed ${
                      darkMode ? "text-gray-400" : "text-gray-600"
                    }`}
                  >
                    {item.description}
                  </p>
                </div>

                {/* Arrow */}
                {idx < steps.length - 1 && (
                  <div className="hidden md:block absolute -right-8 lg:-right-12 top-8">
                    <ArrowRight
                      className={`w-8 h-8 ${
                        darkMode ? "text-gray-800" : "text-gray-200"
                      }`}
                    />
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Benefits Section */}
      <section
        className={`relative z-20 py-20 lg:py-28 ${
          darkMode
            ? "bg-gray-950"
            : "bg-gradient-to-br from-blue-50 to-indigo-50"
        }`}
      >
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-12">
            <h2
              className={`text-4xl md:text-5xl font-bold mb-4 ${
                darkMode ? "text-white" : "text-gray-900"
              }`}
            >
              Why Developers Love AutoDoc
            </h2>
          </div>

          <div className="space-y-4">
            {[
              "Generate READMEs in seconds instead of hours",
              "Professional templates and formatting included",
              "Easy-to-use editor with live preview",
              "Analytics and insights about your repository",
              "Free to use, no credit card required",
              "Export as Markdown or PDF",
            ].map((benefit, idx) => (
              <div
                key={idx}
                className={`flex items-center space-x-4 p-5 rounded-xl transition-all duration-300 hover:scale-102 ${
                  darkMode
                    ? "bg-gray-900 hover:bg-gray-900/70"
                    : "bg-white hover:shadow-md"
                }`}
              >
                <CheckCircle
                  className={`w-6 h-6 flex-shrink-0 ${
                    darkMode ? "text-cyan-400" : "text-blue-600"
                  }`}
                />
                <span
                  className={`text-lg ${
                    darkMode ? "text-gray-300" : "text-gray-700"
                  }`}
                >
                  {benefit}
                </span>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Final CTA Section */}
      <section
        className={`relative z-20 py-20 lg:py-28 ${
          darkMode ? "bg-black" : "bg-white"
        }`}
      >
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
          <div
            className={`rounded-2xl p-12 lg:p-16 text-center shadow-2xl ${
              darkMode
                ? "bg-gradient-to-r from-cyan-900/30 to-blue-900/30 border border-cyan-500/20"
                : "bg-gradient-to-r from-blue-600 to-purple-600 text-white"
            }`}
          >
            <h2
              className={`text-4xl md:text-5xl font-bold mb-4 ${
                darkMode ? "text-white" : ""
              }`}
            >
              Ready to Generate Your README?
            </h2>
            <p className={`text-xl mb-8 ${darkMode ? "text-gray-300" : ""}`}>
              Join thousands of developers creating beautiful documentation
            </p>
            <button
              onClick={() => navigate("/generate")}
              className={`px-10 py-4 rounded-xl font-semibold transition-all duration-300 transform hover:scale-105 ${
                darkMode
                  ? "bg-gradient-to-r from-cyan-500 to-blue-600 text-white hover:from-cyan-600 hover:to-blue-700 shadow-lg shadow-cyan-500/50 hover:shadow-xl"
                  : "bg-white text-purple-600 hover:bg-gray-100 shadow-lg hover:shadow-xl"
              }`}
            >
              Get Started Now
            </button>
          </div>
        </div>
      </section>
    </div>
  );
};

export default HomePage;
