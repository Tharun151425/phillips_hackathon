import React, { useState, useEffect } from "react";
import {
  FileText,
  Eye,
  Edit3,
  Download,
  Copy,
  Check,
  Github,
  Star,
  GitFork,
  Code,
  Users,
  Activity,
} from "lucide-react";

// Dummy data that would come from backend
const dummyReadme = `# Awesome Project

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Version](https://img.shields.io/badge/version-1.0.0-green.svg)

## 🚀 Overview

This is an innovative project that solves real-world problems with elegant solutions. Built with modern technologies and best practices.

## ✨ Features

- **Fast Performance**: Optimized for speed and efficiency
- **Modern UI**: Clean and intuitive user interface
- **Scalable**: Built to grow with your needs
- **Well Documented**: Comprehensive documentation included

## 📦 Installation

\`\`\`bash
npm install awesome-project
\`\`\`

## 🎯 Quick Start

\`\`\`javascript
import { AwesomeProject } from 'awesome-project';

const app = new AwesomeProject();
app.start();
\`\`\`

## 🛠️ Tech Stack

- React
- Node.js
- TypeScript
- Tailwind CSS

## 📊 Usage Examples

Here's how to use the main features:

\`\`\`javascript
// Example 1: Basic usage
const result = app.process(data);

// Example 2: Advanced configuration
const result = app.process(data, {
  mode: 'advanced',
  options: { cache: true }
});
\`\`\`

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👥 Authors

- **Your Name** - *Initial work*

## 🙏 Acknowledgments

- Hat tip to anyone whose code was used
- Inspiration
- etc`;

const dummyAnalytics = {
  stars: 1247,
  forks: 342,
  contributors: 28,
  commits: 1563,
  languages: [
    { name: "JavaScript", percentage: 45 },
    { name: "TypeScript", percentage: 35 },
    { name: "CSS", percentage: 15 },
    { name: "HTML", percentage: 5 },
  ],
  activity: [
    { month: "Jan", commits: 120 },
    { month: "Feb", commits: 145 },
    { month: "Mar", commits: 178 },
    { month: "Apr", commits: 156 },
    { month: "May", commits: 190 },
    { month: "Jun", commits: 167 },
  ],
};

const AutoDoc = () => {
  const [markdown, setMarkdown] = useState(dummyReadme);
  const [mode, setMode] = useState("preview"); // 'edit' or 'preview'
  const [copied, setCopied] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [repoUrl, setRepoUrl] = useState("");

  // Simple markdown to HTML converter
  const renderMarkdown = (text) => {
    let html = text
      .replace(
        /^### (.*$)/gim,
        '<h3 class="text-xl font-bold mt-6 mb-3 text-gray-800">$1</h3>'
      )
      .replace(
        /^## (.*$)/gim,
        '<h2 class="text-2xl font-bold mt-8 mb-4 text-gray-900">$1</h2>'
      )
      .replace(
        /^# (.*$)/gim,
        '<h1 class="text-4xl font-bold mt-4 mb-6 text-gray-900">$1</h1>'
      )
      .replace(
        /\*\*(.*?)\*\*/g,
        '<strong class="font-semibold text-gray-900">$1</strong>'
      )
      .replace(/\*(.*?)\*/g, '<em class="italic">$1</em>')
      .replace(
        /```(\w+)?\n([\s\S]*?)```/g,
        '<pre class="bg-gray-900 text-gray-100 p-4 rounded-lg overflow-x-auto my-4"><code>$2</code></pre>'
      )
      .replace(
        /`([^`]+)`/g,
        '<code class="bg-gray-100 text-red-600 px-2 py-1 rounded text-sm">$1</code>'
      )
      .replace(/^\- (.*$)/gim, '<li class="ml-4 mb-2">$1</li>')
      .replace(
        /!\[([^\]]*)\]\(([^)]+)\)/g,
        '<img src="$2" alt="$1" class="inline-block rounded" />'
      )
      .replace(
        /\[([^\]]+)\]\(([^)]+)\)/g,
        '<a href="$2" class="text-blue-600 hover:underline">$1</a>'
      )
      .replace(/\n\n/g, '</p><p class="mb-4 text-gray-700 leading-relaxed">');

    return (
      '<div class="markdown-content">' +
      '<p class="mb-4 text-gray-700 leading-relaxed">' +
      html +
      "</p>" +
      "</div>"
    );
  };

  const handleCopy = () => {
    navigator.clipboard.writeText(markdown);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleDownload = () => {
    const blob = new Blob([markdown], { type: "text/markdown" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "README.md";
    a.click();
  };

  const handleGenerate = () => {
    setIsLoading(true);
    // Simulate API call
    setTimeout(() => {
      setIsLoading(false);
      setMarkdown(dummyReadme);
    }, 2000);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-50">
      {/* Header */}
      <header className="bg-white/80 backdrop-blur-sm border-b border-gray-200 sticky top-0 z-50 shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className="bg-gradient-to-br from-blue-600 to-indigo-600 p-2 rounded-lg shadow-lg transform hover:scale-105 transition-transform">
                <FileText className="w-6 h-6 text-white" />
              </div>
              <h1 className="text-2xl font-bold bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">
                AutoDoc
              </h1>
            </div>
            <a
              href="https://github.com"
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center space-x-2 px-4 py-2 bg-gray-900 text-white rounded-lg hover:bg-gray-800 transition-colors"
            >
              <Github className="w-5 h-5" />
              <span className="hidden sm:inline">GitHub</span>
            </a>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Hero Section */}
        <div className="text-center mb-12 animate-fade-in">
          <h2 className="text-4xl sm:text-5xl font-bold text-gray-900 mb-4">
            Generate Professional READMEs
          </h2>
          <p className="text-lg text-gray-600 mb-8">
            Transform your GitHub repository into a beautifully documented
            project
          </p>

          {/* Input Section */}
          <div className="max-w-3xl mx-auto">
            <div className="flex flex-col sm:flex-row gap-3 mb-4">
              <input
                type="text"
                placeholder="https://github.com/username/repository"
                value={repoUrl}
                onChange={(e) => setRepoUrl(e.target.value)}
                className="flex-1 px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent outline-none transition-all"
              />
              <button
                onClick={handleGenerate}
                disabled={isLoading}
                className="px-8 py-3 bg-gradient-to-r from-blue-600 to-indigo-600 text-white rounded-lg font-semibold hover:from-blue-700 hover:to-indigo-700 transition-all transform hover:scale-105 disabled:opacity-50 disabled:cursor-not-allowed shadow-lg"
              >
                {isLoading ? (
                  <span className="flex items-center space-x-2">
                    <Activity className="w-5 h-5 animate-spin" />
                    <span>Generating...</span>
                  </span>
                ) : (
                  "Generate README"
                )}
              </button>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Main Content */}
          <div className="lg:col-span-2 space-y-6">
            {/* Analytics Cards */}
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
              {[
                {
                  icon: Star,
                  label: "Stars",
                  value: dummyAnalytics.stars,
                  color: "yellow",
                },
                {
                  icon: GitFork,
                  label: "Forks",
                  value: dummyAnalytics.forks,
                  color: "blue",
                },
                {
                  icon: Users,
                  label: "Contributors",
                  value: dummyAnalytics.contributors,
                  color: "green",
                },
                {
                  icon: Code,
                  label: "Commits",
                  value: dummyAnalytics.commits,
                  color: "purple",
                },
              ].map((stat, idx) => (
                <div
                  key={idx}
                  className="bg-white rounded-xl p-4 shadow-md hover:shadow-xl transition-all transform hover:-translate-y-1 border border-gray-100"
                >
                  <div
                    className={`inline-flex p-2 rounded-lg bg-${stat.color}-100 mb-2`}
                  >
                    <stat.icon className={`w-5 h-5 text-${stat.color}-600`} />
                  </div>
                  <div className="text-2xl font-bold text-gray-900">
                    {stat.value.toLocaleString()}
                  </div>
                  <div className="text-sm text-gray-600">{stat.label}</div>
                </div>
              ))}
            </div>

            {/* Editor/Preview Section */}
            <div className="bg-white rounded-xl shadow-lg border border-gray-200 overflow-hidden">
              {/* Toolbar */}
              <div className="bg-gradient-to-r from-gray-50 to-gray-100 border-b border-gray-200 px-4 py-3">
                <div className="flex items-center justify-between">
                  <div className="flex space-x-2">
                    <button
                      onClick={() => setMode("edit")}
                      className={`flex items-center space-x-2 px-4 py-2 rounded-lg transition-all ${
                        mode === "edit"
                          ? "bg-blue-600 text-white shadow-md"
                          : "bg-white text-gray-700 hover:bg-gray-50"
                      }`}
                    >
                      <Edit3 className="w-4 h-4" />
                      <span className="hidden sm:inline">Edit</span>
                    </button>
                    <button
                      onClick={() => setMode("preview")}
                      className={`flex items-center space-x-2 px-4 py-2 rounded-lg transition-all ${
                        mode === "preview"
                          ? "bg-blue-600 text-white shadow-md"
                          : "bg-white text-gray-700 hover:bg-gray-50"
                      }`}
                    >
                      <Eye className="w-4 h-4" />
                      <span className="hidden sm:inline">Preview</span>
                    </button>
                  </div>
                  <div className="flex space-x-2">
                    <button
                      onClick={handleCopy}
                      className="flex items-center space-x-2 px-4 py-2 bg-white text-gray-700 rounded-lg hover:bg-gray-50 transition-colors border border-gray-200"
                    >
                      {copied ? (
                        <Check className="w-4 h-4 text-green-600" />
                      ) : (
                        <Copy className="w-4 h-4" />
                      )}
                      <span className="hidden sm:inline">
                        {copied ? "Copied!" : "Copy"}
                      </span>
                    </button>
                    <button
                      onClick={handleDownload}
                      className="flex items-center space-x-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors shadow-md"
                    >
                      <Download className="w-4 h-4" />
                      <span className="hidden sm:inline">Download</span>
                    </button>
                  </div>
                </div>
              </div>

              {/* Content Area */}
              <div className="p-6 min-h-[600px] max-h-[800px] overflow-y-auto">
                {mode === "edit" ? (
                  <textarea
                    value={markdown}
                    onChange={(e) => setMarkdown(e.target.value)}
                    className="w-full h-full min-h-[550px] font-mono text-sm outline-none resize-none"
                    placeholder="Write your README in markdown..."
                  />
                ) : (
                  <div
                    className="prose prose-blue max-w-none"
                    dangerouslySetInnerHTML={{
                      __html: renderMarkdown(markdown),
                    }}
                  />
                )}
              </div>
            </div>
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            {/* Language Distribution */}
            <div className="bg-white rounded-xl shadow-lg p-6 border border-gray-200">
              <h3 className="text-lg font-bold text-gray-900 mb-4 flex items-center">
                <Code className="w-5 h-5 mr-2 text-blue-600" />
                Languages
              </h3>
              <div className="space-y-3">
                {dummyAnalytics.languages.map((lang, idx) => (
                  <div key={idx}>
                    <div className="flex justify-between text-sm mb-1">
                      <span className="text-gray-700 font-medium">
                        {lang.name}
                      </span>
                      <span className="text-gray-600">{lang.percentage}%</span>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-2 overflow-hidden">
                      <div
                        className="bg-gradient-to-r from-blue-500 to-indigo-500 h-2 rounded-full transition-all duration-500"
                        style={{ width: `${lang.percentage}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Activity Chart */}
            <div className="bg-white rounded-xl shadow-lg p-6 border border-gray-200">
              <h3 className="text-lg font-bold text-gray-900 mb-4 flex items-center">
                <Activity className="w-5 h-5 mr-2 text-green-600" />
                Activity
              </h3>
              <div className="flex items-end justify-between h-32 space-x-2">
                {dummyAnalytics.activity.map((month, idx) => (
                  <div key={idx} className="flex flex-col items-center flex-1">
                    <div
                      className="w-full bg-gradient-to-t from-green-500 to-emerald-400 rounded-t-lg hover:from-green-600 hover:to-emerald-500 transition-all transform hover:scale-105 cursor-pointer"
                      style={{ height: `${(month.commits / 200) * 100}%` }}
                      title={`${month.month}: ${month.commits} commits`}
                    />
                    <span className="text-xs text-gray-600 mt-2">
                      {month.month}
                    </span>
                  </div>
                ))}
              </div>
            </div>

            {/* Quick Tips */}
            <div className="bg-gradient-to-br from-blue-50 to-indigo-50 rounded-xl p-6 border border-blue-200">
              <h3 className="text-lg font-bold text-gray-900 mb-3">
                ✨ Quick Tips
              </h3>
              <ul className="space-y-2 text-sm text-gray-700">
                <li className="flex items-start">
                  <span className="text-blue-600 mr-2">•</span>
                  <span>Use emojis to make sections stand out</span>
                </li>
                <li className="flex items-start">
                  <span className="text-blue-600 mr-2">•</span>
                  <span>Include code examples for clarity</span>
                </li>
                <li className="flex items-start">
                  <span className="text-blue-600 mr-2">•</span>
                  <span>Add badges for visual appeal</span>
                </li>
                <li className="flex items-start">
                  <span className="text-blue-600 mr-2">•</span>
                  <span>Keep it concise and organized</span>
                </li>
              </ul>
            </div>
          </div>
        </div>
      </div>

      {/* Footer */}
      <footer className="bg-white/80 backdrop-blur-sm border-t border-gray-200 mt-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="text-center text-gray-600 text-sm">
            <p>Built with ❤️ using React & Tailwind CSS</p>
          </div>
        </div>
      </footer>
    </div>
  );
};

export default AutoDoc;
