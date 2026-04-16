import React, { useState, useRef } from "react";
import {
  Eye,
  Edit3,
  Download,
  Copy,
  Check,
  Star,
  GitFork,
  Code,
  Users,
  Activity,
  Workflow,
  ChevronRight,
  Sparkles,
  FileText,
  GitBranch,
  Box,
  Loader2,
  Terminal,
  ChevronDown,
  Apple,
  Monitor,
  X,
  Search,
  Database,
  Cpu,
  CheckCircle,
  Circle,
  Zap,
  BookOpen,
  RefreshCw,
} from "lucide-react";
import { FlowchartModal } from "../components/ui/FlowchartModal";

// Default placeholder README
const placeholderReadme = `# Welcome to AutoDoc

Enter a GitHub repository URL above and click **Generate** to create comprehensive documentation.

## What you'll get:

- 📝 **Professional README** - AI-generated documentation tailored to your project
- 📊 **Architecture Flowcharts** - Visual diagrams of your codebase structure
- 🎯 **Similar Projects** - References from our curated template database

## How it works:

1. **Extract** - We analyze your repository structure and code
2. **Search** - Find similar README templates using RAG
3. **Generate** - AI creates custom documentation for your project

---

*Powered by Gemini AI and semantic search*`;

export function GeneratePage({ darkMode }) {
  const [markdown, setMarkdown] = useState(placeholderReadme);
  const [mode, setMode] = useState("preview");
  const [copied, setCopied] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [repoUrl, setRepoUrl] = useState("");
  const [selectedFlowchart, setSelectedFlowchart] = useState(null);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [activeSection, setActiveSection] = useState("readme");
  const [flowcharts, setFlowcharts] = useState([]);
  const [showInstructions, setShowInstructions] = useState(false);
  const [loadingStep, setLoadingStep] = useState(0);
  const [similarReadmes, setSimilarReadmes] = useState([]);
  const [extractedFeatures, setExtractedFeatures] = useState(null);
  const [hasGenerated, setHasGenerated] = useState(false);
  const [error, setError] = useState(null);

  // Selection editing state
  const [highlightedText, setHighlightedText] = useState("");
  const [startIndex, setStartIndex] = useState(null);
  const [showPopup, setShowPopup] = useState(false);
  const [popupPosition, setPopupPosition] = useState({ top: 0, left: 0 });
  const [instruction, setInstruction] = useState("");
  const [isRegenerating, setIsRegenerating] = useState(false);
  const textareaRef = useRef(null);
  const lastMousePosition = useRef({ x: 0, y: 0 });
  const capturedMarkdown = useRef("");

  // Loading steps for the animation
  const loadingSteps = [
    {
      id: 1,
      label: "Cloning repository",
      icon: GitFork,
      description: "Downloading source code...",
    },
    {
      id: 2,
      label: "Analyzing codebase",
      icon: Search,
      description: "Extracting features and tech stack...",
    },
    {
      id: 3,
      label: "Searching templates",
      icon: Database,
      description: "Finding similar README examples...",
    },
    {
      id: 4,
      label: "Generating README",
      icon: FileText,
      description: "AI is writing documentation...",
    },
    {
      id: 5,
      label: "Creating flowcharts",
      icon: Workflow,
      description: "Building architecture diagrams...",
    },
  ];

  // Handle mouse movement for popup positioning
  const handleMouseMove = (e) => {
    lastMousePosition.current = { x: e.clientX, y: e.clientY };
  };

  // Handle text selection in the textarea
  const handleTextSelection = (e) => {
    if (showPopup) return; // Don't update selection if popup is already showing

    const textarea = e.target;
    const start = textarea.selectionStart;
    const end = textarea.selectionEnd;

    if (start !== end) {
      const selectedText = textarea.value.substring(start, end);
      // Capture the exact textarea value at selection time (ref for immediate access)
      // This ensures indices match since browsers normalize \r\n to \n on Windows
      capturedMarkdown.current = textarea.value;
      setHighlightedText(selectedText);
      setStartIndex(start);

      // Calculate popup position based on mouse position
      const container = textarea.parentElement;
      const containerRect = container.getBoundingClientRect();

      // Use event coordinates if available, otherwise use last known mouse position
      const mouseX = e.clientX || lastMousePosition.current.x;
      const mouseY = e.clientY || lastMousePosition.current.y;

      const top = mouseY - containerRect.top + 20;
      const left = Math.min(
        mouseX - containerRect.left,
        containerRect.width - 300
      );

      setPopupPosition({ top, left: Math.max(left, 10) });
      setShowPopup(true);
    }
  };

  // Cancel the selection popup
  const handleCancel = () => {
    setShowPopup(false);
    setInstruction("");
    setHighlightedText("");
    setStartIndex(null);
  };

  // Regenerate the selected text using the backend API
  const handleRegenerate = async () => {
    if (!instruction.trim()) return;

    setIsRegenerating(true);

    try {
      const response = await fetch("http://localhost:8080/edit-selection", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          full_readme: capturedMarkdown.current,
          highlighted_text: highlightedText,
          start_index: startIndex,
          instruction: instruction,
        }),
      });

      const data = await response.json();

      if (response.ok && data.updated_readme) {
        setMarkdown(data.updated_readme);
        console.log("README updated successfully");
      } else {
        console.error("Error from API:", data.error || "Unknown error");
      }
    } catch (error) {
      console.error("Failed to call API:", error);
    } finally {
      setIsRegenerating(false);
      setShowPopup(false);
      setInstruction("");
      setHighlightedText("");
      setStartIndex(null);
    }
  };

  const renderMarkdown = (text) => {
    if (!text) return '<div class="markdown-content"></div>';

    // Don't escape HTML - allow HTML tags in markdown (common in GitHub READMEs)
    // This allows <div align="center">, <img>, <a>, etc. to render properly
    let html = text;

    // Process code blocks FIRST (before other transformations)
    html = html.replace(/```(\w*)\n([\s\S]*?)```/g, (match, lang, code) => {
      // Escape HTML inside code blocks only
      const cleanCode = code
        .trim()
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;");
      return `<pre class="${
        darkMode ? "bg-gray-900 border border-cyan-500/20" : "bg-gray-900"
      } text-gray-100 p-4 rounded-lg overflow-x-auto my-4 whitespace-pre-wrap"><code class="language-${
        lang || "text"
      }">${cleanCode}</code></pre>`;
    });

    // Inline code (after code blocks to avoid conflicts)
    html = html.replace(
      /`([^`\n]+)`/g,
      `<code class="${
        darkMode
          ? "bg-cyan-500/10 text-cyan-400 border border-cyan-500/20"
          : "bg-gray-100 text-red-600"
      } px-2 py-1 rounded text-sm font-mono">$1</code>`
    );

    // Headers (process in order: h4, h3, h2, h1 to avoid conflicts)
    html = html.replace(
      /^#### (.*$)/gim,
      `<h4 class="text-lg font-bold mt-5 mb-2 ${
        darkMode ? "text-gray-200" : "text-gray-800"
      }">$1</h4>`
    );
    html = html.replace(
      /^### (.*$)/gim,
      `<h3 class="text-xl font-bold mt-6 mb-3 ${
        darkMode ? "text-gray-200" : "text-gray-800"
      }">$1</h3>`
    );
    html = html.replace(
      /^## (.*$)/gim,
      `<h2 class="text-2xl font-bold mt-8 mb-4 ${
        darkMode ? "text-gray-100" : "text-gray-900"
      }">$1</h2>`
    );
    html = html.replace(
      /^# (.*$)/gim,
      `<h1 class="text-4xl font-bold mt-4 mb-6 ${
        darkMode ? "text-gray-100" : "text-gray-900"
      }">$1</h1>`
    );

    // Bold text
    html = html.replace(
      /\*\*([^*]+)\*\*/g,
      `<strong class="font-semibold ${
        darkMode ? "text-cyan-400" : "text-gray-900"
      }">$1</strong>`
    );

    // Italic text
    html = html.replace(
      /(?<!\*)\*([^*]+)\*(?!\*)/g,
      '<em class="italic">$1</em>'
    );

    // Images (before links)
    html = html.replace(
      /!\[([^\]]*)\]\(([^)]+)\)/g,
      '<img src="$2" alt="$1" class="max-w-full rounded my-4" />'
    );

    // Links
    html = html.replace(
      /\[([^\]]+)\]\(([^)]+)\)/g,
      `<a href="$2" target="_blank" rel="noopener noreferrer" class="${
        darkMode
          ? "text-cyan-400 hover:text-cyan-300 underline"
          : "text-blue-600 hover:underline"
      }">$1</a>`
    );

    // Unordered lists
    html = html.replace(
      /^[\-\*] (.*$)/gim,
      `<li class="ml-6 mb-1 list-disc ${
        darkMode ? "text-gray-300" : "text-gray-700"
      }">$1</li>`
    );

    // Ordered lists
    html = html.replace(
      /^\d+\. (.*$)/gim,
      `<li class="ml-6 mb-1 list-decimal ${
        darkMode ? "text-gray-300" : "text-gray-700"
      }">$1</li>`
    );

    // Wrap consecutive list items in ul/ol
    html = html.replace(
      /(<li class="ml-6 mb-1 list-disc[^>]*>.*?<\/li>\n?)+/g,
      `<ul class="my-4">$&</ul>`
    );
    html = html.replace(
      /(<li class="ml-6 mb-1 list-decimal[^>]*>.*?<\/li>\n?)+/g,
      `<ol class="my-4">$&</ol>`
    );

    // Horizontal rules
    html = html.replace(
      /^---$/gim,
      `<hr class="my-6 border-t ${
        darkMode ? "border-gray-700" : "border-gray-300"
      }" />`
    );

    // Blockquotes (> at start of line)
    html = html.replace(
      /^> (.*$)/gim,
      `<blockquote class="border-l-4 ${
        darkMode
          ? "border-cyan-500 bg-gray-800/50"
          : "border-blue-500 bg-gray-50"
      } pl-4 py-2 my-4 italic ${
        darkMode ? "text-gray-300" : "text-gray-700"
      }">$1</blockquote>`
    );

    // Paragraphs (convert double newlines)
    html = html.replace(
      /\n\n/g,
      `</p><p class="mb-4 ${
        darkMode ? "text-gray-300" : "text-gray-700"
      } leading-relaxed">`
    );

    // Single newlines to <br> (but not inside pre/code blocks and not before/after HTML tags)
    html = html.replace(/(?<!>)\n(?!<)/g, "<br />");

    // Add styling classes to HTML elements that might be in the markdown
    // Style tables
    html = html.replace(
      /<table/g,
      `<table class="w-full my-4 border-collapse ${
        darkMode ? "border-gray-700" : "border-gray-300"
      }"`
    );
    html = html.replace(
      /<th/g,
      `<th class="border px-4 py-2 ${
        darkMode ? "border-gray-700 bg-gray-800" : "border-gray-300 bg-gray-100"
      }"`
    );
    html = html.replace(
      /<td/g,
      `<td class="border px-4 py-2 ${
        darkMode ? "border-gray-700" : "border-gray-300"
      }"`
    );

    // Style div alignment
    html = html.replace(
      /<div align="center"/g,
      '<div align="center" class="text-center"'
    );

    // Style images that don't have classes
    html = html.replace(
      /<img(?![^>]*class=)/g,
      `<img class="max-w-full rounded my-2 inline-block"`
    );

    // Style badges (images inside links with shields.io or badge URLs)
    html = html.replace(
      /(<a[^>]*>)\s*(<img[^>]*(?:shields\.io|badge)[^>]*>)\s*(<\/a>)/gi,
      "$1$2$3"
    );

    return (
      '<div class="markdown-content prose max-w-none">' +
      `<div class="${
        darkMode ? "text-gray-300" : "text-gray-700"
      } leading-relaxed">` +
      html +
      "</div>" +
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
    URL.revokeObjectURL(url);
  };

  const handleGenerate = async () => {
    if (!repoUrl.trim()) {
      setError("Please enter a repository URL");
      return;
    }

    setIsLoading(true);
    setError(null);
    setLoadingStep(1);
    setHasGenerated(false);

    try {
      // Simulate step progression with actual timing estimates
      const stepInterval = setInterval(() => {
        setLoadingStep((prev) => {
          if (prev < 5) return prev + 1;
          return prev;
        });
      }, 8000); // Move to next step every 8 seconds

      // Call the new generate-docs endpoint
      const response = await fetch("http://localhost:8080/api/generate-docs", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          repo_url: repoUrl,
        }),
      });

      clearInterval(stepInterval);
      setLoadingStep(5);

      const result = await response.json();

      if (response.ok && result.success) {
        console.log("Generation successful:", result);

        // Update state with the generated content
        const data = result.data;

        // Set the generated README
        if (data.generated_readme) {
          setMarkdown(data.generated_readme);
        }

        // Set the flowcharts (convert from array of strings to array of objects)
        if (data.flowcharts && data.flowcharts.length > 0) {
          const formattedFlowcharts = data.flowcharts.map((code, index) => ({
            id: index + 1,
            name: getFlowchartName(code, index),
            description: getFlowchartDescription(code, index),
            icon: getFlowchartIcon(index),
            code: code,
          }));
          setFlowcharts(formattedFlowcharts);
        } else {
          setFlowcharts([]);
        }

        // Set similar READMEs
        if (data.similar_readmes) {
          setSimilarReadmes(data.similar_readmes);
        }

        // Set extracted features
        if (data.extracted_features) {
          setExtractedFeatures(data.extracted_features);
        }

        setHasGenerated(true);
      } else {
        console.error("Generation failed:", result.error);
        setError(result.error || "Failed to generate documentation");
      }
    } catch (error) {
      console.error("Error calling backend:", error);
      setError(
        `Connection error: ${error.message}. Make sure the backend is running.`
      );
    } finally {
      setIsLoading(false);
      setLoadingStep(0);
    }
  };

  // Helper functions to extract flowchart info from code
  const getFlowchartName = (code, index) => {
    const names = [
      "System Architecture",
      "Data Flow",
      "Component Hierarchy",
      "Process Flow",
    ];
    if (code.toLowerCase().includes("auth")) return "Authentication Flow";
    if (code.toLowerCase().includes("api")) return "API Architecture";
    if (
      code.toLowerCase().includes("database") ||
      code.toLowerCase().includes("db")
    )
      return "Database Schema";
    if (code.toLowerCase().includes("deploy")) return "Deployment Pipeline";
    return names[index % names.length];
  };

  const getFlowchartDescription = (code, index) => {
    const descriptions = [
      "High-level system architecture overview",
      "Data flow through the application",
      "Component and module hierarchy",
      "Process and workflow visualization",
    ];
    return descriptions[index % descriptions.length];
  };

  const getFlowchartIcon = (index) => {
    const icons = [Box, Workflow, GitBranch, Cpu];
    return icons[index % icons.length];
  };

  const openFlowchartModal = (flowchart) => {
    setSelectedFlowchart(flowchart);
    setIsModalOpen(true);
  };

  // Get analytics from extracted features
  const getAnalytics = () => {
    if (!extractedFeatures) {
      return {
        stars: 0,
        forks: 0,
        contributors: 0,
        commits: 0,
        languages: [],
      };
    }

    const fileTypes = extractedFeatures.project_observations?.file_types || {};
    const languages = Object.entries(fileTypes)
      .filter(([ext]) =>
        [
          ".js",
          ".jsx",
          ".ts",
          ".tsx",
          ".py",
          ".java",
          ".go",
          ".rs",
          ".cpp",
          ".c",
        ].includes(ext)
      )
      .map(([ext, count], idx) => ({
        name: getLanguageName(ext),
        percentage: Math.round(
          (count /
            Math.max(
              extractedFeatures.project_observations?.total_files || 1,
              1
            )) *
            100
        ),
        color: getLanguageColor(idx),
      }))
      .slice(0, 4);

    return {
      stars: 0,
      forks: 0,
      contributors: extractedFeatures.contributors?.length || 0,
      commits: 0,
      languages:
        languages.length > 0
          ? languages
          : [
              {
                name:
                  extractedFeatures.project_observations?.main_language ||
                  "Unknown",
                percentage: 100,
                color: "from-cyan-400 to-blue-500",
              },
            ],
    };
  };

  const getLanguageName = (ext) => {
    const map = {
      ".js": "JavaScript",
      ".jsx": "React JSX",
      ".ts": "TypeScript",
      ".tsx": "React TSX",
      ".py": "Python",
      ".java": "Java",
      ".go": "Go",
      ".rs": "Rust",
      ".cpp": "C++",
      ".c": "C",
    };
    return map[ext] || ext;
  };

  const getLanguageColor = (idx) => {
    const colors = [
      "from-yellow-400 to-orange-500",
      "from-blue-400 to-cyan-500",
      "from-pink-400 to-purple-500",
      "from-green-400 to-emerald-500",
    ];
    return colors[idx % colors.length];
  };

  const analytics = getAnalytics();

  return (
    <div className="min-h-screen py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Hero Section */}
        <div className="mb-12">
          <div className="flex items-center space-x-3 mb-4">
            <div className="p-3 rounded-xl bg-gradient-to-br from-cyan-500 to-blue-600 shadow-lg shadow-cyan-500/30">
              <Sparkles className="w-6 h-6 text-white" />
            </div>
            <div>
              <h1
                className={`text-3xl font-bold ${
                  darkMode ? "text-white" : "text-gray-900"
                }`}
              >
                README Generator
              </h1>
              <p
                className={`text-sm ${
                  darkMode ? "text-gray-400" : "text-gray-600"
                }`}
              >
                Generate comprehensive documentation for your repository
              </p>
            </div>
          </div>

          {/* URL Input Section */}
          <div
            className={`p-6 rounded-2xl ${
              darkMode
                ? "bg-gradient-to-br from-gray-900 to-gray-800 border border-cyan-500/20"
                : "bg-gradient-to-br from-gray-50 to-white border border-gray-200"
            } shadow-xl`}
          >
            <div className="flex flex-col sm:flex-row gap-4">
              <div className="flex-1 relative">
                <div className="absolute inset-y-0 left-4 flex items-center pointer-events-none">
                  <GitFork
                    className={`w-5 h-5 ${
                      darkMode ? "text-gray-500" : "text-gray-400"
                    }`}
                  />
                </div>
                <input
                  type="text"
                  placeholder="https://github.com/username/repository"
                  value={repoUrl}
                  onChange={(e) => setRepoUrl(e.target.value)}
                  onKeyDown={(e) =>
                    e.key === "Enter" && !isLoading && handleGenerate()
                  }
                  disabled={isLoading}
                  className={`w-full pl-12 pr-4 py-4 rounded-xl outline-none transition-all text-lg ${
                    darkMode
                      ? "bg-gray-800 border-2 border-cyan-500/30 focus:border-cyan-500 text-white placeholder-gray-500"
                      : "bg-white border-2 border-gray-200 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  } ${isLoading ? "opacity-50" : ""}`}
                />
              </div>
              <button
                onClick={handleGenerate}
                disabled={isLoading}
                className="px-10 py-4 bg-gradient-to-r from-cyan-500 to-blue-600 text-white rounded-xl font-bold text-lg hover:from-cyan-600 hover:to-blue-700 transition-all transform hover:scale-105 disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:scale-100 shadow-lg shadow-cyan-500/30 flex items-center justify-center space-x-2"
              >
                {isLoading ? (
                  <>
                    <Loader2 className="w-5 h-5 animate-spin" />
                    <span>Generating...</span>
                  </>
                ) : (
                  <>
                    <Sparkles className="w-5 h-5" />
                    <span>Generate</span>
                  </>
                )}
              </button>
            </div>

            {/* Error Message */}
            {error && (
              <div className="mt-4 p-4 rounded-xl bg-red-500/10 border border-red-500/30 text-red-400 flex items-start space-x-3">
                <X className="w-5 h-5 flex-shrink-0 mt-0.5" />
                <div>
                  <p className="font-semibold">Error</p>
                  <p className="text-sm opacity-80">{error}</p>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Loading Animation */}
        {isLoading && (
          <div
            className={`mb-8 p-8 rounded-2xl ${
              darkMode
                ? "bg-gradient-to-br from-gray-900 to-gray-800 border border-cyan-500/20"
                : "bg-gradient-to-br from-gray-50 to-white border border-gray-200"
            } shadow-xl`}
          >
            <div className="flex items-center justify-center mb-8">
              <div className="relative">
                <div className="w-20 h-20 rounded-full border-4 border-cyan-500/20 flex items-center justify-center">
                  <div className="w-16 h-16 rounded-full border-4 border-t-cyan-500 border-r-cyan-500 border-b-transparent border-l-transparent animate-spin" />
                </div>
                <div className="absolute inset-0 flex items-center justify-center">
                  <Zap className="w-8 h-8 text-cyan-500 animate-pulse" />
                </div>
              </div>
            </div>

            <h3
              className={`text-xl font-bold text-center mb-2 ${
                darkMode ? "text-white" : "text-gray-900"
              }`}
            >
              Generating Documentation
            </h3>
            <p
              className={`text-center mb-8 ${
                darkMode ? "text-gray-400" : "text-gray-600"
              }`}
            >
              This may take 30-60 seconds depending on the repository size
            </p>

            <div className="max-w-md mx-auto space-y-4">
              {loadingSteps.map((step) => {
                const StepIcon = step.icon;
                const isActive = loadingStep === step.id;
                const isComplete = loadingStep > step.id;

                return (
                  <div
                    key={step.id}
                    className={`flex items-center space-x-4 p-4 rounded-xl transition-all duration-500 ${
                      isActive
                        ? darkMode
                          ? "bg-cyan-500/10 border border-cyan-500/30"
                          : "bg-cyan-50 border border-cyan-200"
                        : isComplete
                        ? darkMode
                          ? "bg-green-500/10 border border-green-500/20"
                          : "bg-green-50 border border-green-200"
                        : darkMode
                        ? "bg-gray-800/50 border border-gray-700"
                        : "bg-gray-100 border border-gray-200"
                    }`}
                  >
                    <div
                      className={`flex-shrink-0 w-10 h-10 rounded-full flex items-center justify-center transition-all ${
                        isComplete
                          ? "bg-green-500 text-white"
                          : isActive
                          ? "bg-gradient-to-r from-cyan-500 to-blue-600 text-white"
                          : darkMode
                          ? "bg-gray-700 text-gray-400"
                          : "bg-gray-200 text-gray-500"
                      }`}
                    >
                      {isComplete ? (
                        <CheckCircle className="w-5 h-5" />
                      ) : isActive ? (
                        <StepIcon className="w-5 h-5 animate-pulse" />
                      ) : (
                        <Circle className="w-5 h-5" />
                      )}
                    </div>
                    <div className="flex-1 min-w-0">
                      <p
                        className={`font-semibold truncate ${
                          isActive || isComplete
                            ? darkMode
                              ? "text-white"
                              : "text-gray-900"
                            : darkMode
                            ? "text-gray-400"
                            : "text-gray-500"
                        }`}
                      >
                        {step.label}
                      </p>
                      {isActive && (
                        <p
                          className={`text-sm ${
                            darkMode ? "text-cyan-400" : "text-cyan-600"
                          } animate-pulse`}
                        >
                          {step.description}
                        </p>
                      )}
                    </div>
                    {isActive && (
                      <Loader2 className="w-5 h-5 text-cyan-500 animate-spin" />
                    )}
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {/* Similar READMEs Section */}
        {hasGenerated && similarReadmes.length > 0 && (
          <div className="mb-8">
            <h3
              className={`text-lg font-bold mb-4 flex items-center ${
                darkMode ? "text-white" : "text-gray-900"
              }`}
            >
              <BookOpen className="w-5 h-5 mr-2 text-cyan-500" />
              Similar README Templates Found
            </h3>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
              {similarReadmes.map((readme, idx) => (
                <div
                  key={idx}
                  className={`p-4 rounded-xl ${
                    darkMode
                      ? "bg-gray-900/50 border border-cyan-500/20 hover:border-cyan-500/40"
                      : "bg-white border border-gray-200 hover:border-blue-300"
                  } transition-all`}
                >
                  <div className="flex items-start justify-between mb-2">
                    <h4
                      className={`font-semibold truncate ${
                        darkMode ? "text-white" : "text-gray-900"
                      }`}
                    >
                      {readme.title || "README Template"}
                    </h4>
                    <span
                      className={`text-xs px-2 py-1 rounded-full ${
                        darkMode
                          ? "bg-cyan-500/20 text-cyan-400"
                          : "bg-cyan-100 text-cyan-700"
                      }`}
                    >
                      {(readme.similarity_score * 100).toFixed(0)}% match
                    </span>
                  </div>
                  <p
                    className={`text-sm line-clamp-2 ${
                      darkMode ? "text-gray-400" : "text-gray-600"
                    }`}
                  >
                    {readme.content_preview?.substring(0, 100) ||
                      "No preview available"}
                    ...
                  </p>
                  {readme.source && (
                    <p
                      className={`text-xs mt-2 ${
                        darkMode ? "text-gray-500" : "text-gray-400"
                      }`}
                    >
                      Source: {readme.source}
                    </p>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Stats Cards */}
        {hasGenerated && (
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mb-8">
            {[
              {
                icon: Code,
                label: "Tech Stack",
                value: extractedFeatures?.tech_stack?.length || 0,
                gradient: "from-purple-400 to-pink-500",
              },
              {
                icon: FileText,
                label: "Files Analyzed",
                value: extractedFeatures?.file_summaries?.length || 0,
                gradient: "from-blue-400 to-cyan-500",
              },
              {
                icon: Users,
                label: "Contributors",
                value: extractedFeatures?.contributors?.length || 0,
                gradient: "from-green-400 to-emerald-500",
              },
              {
                icon: Workflow,
                label: "Flowcharts",
                value: flowcharts.length,
                gradient: "from-yellow-400 to-orange-500",
              },
            ].map((stat, idx) => (
              <div
                key={idx}
                className={`p-5 rounded-xl transition-all transform hover:-translate-y-1 cursor-default ${
                  darkMode
                    ? "bg-gray-900/70 border border-cyan-500/20 hover:border-cyan-500/50"
                    : "bg-white border border-gray-200 hover:shadow-lg"
                }`}
              >
                <div
                  className={`inline-flex p-2.5 rounded-lg bg-gradient-to-br ${stat.gradient} mb-3`}
                >
                  <stat.icon className="w-5 h-5 text-white" />
                </div>
                <div
                  className={`text-2xl font-bold ${
                    darkMode ? "text-white" : "text-gray-900"
                  }`}
                >
                  {stat.value.toLocaleString()}
                </div>
                <div
                  className={`text-sm ${
                    darkMode ? "text-gray-400" : "text-gray-600"
                  }`}
                >
                  {stat.label}
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Section Toggle */}
        {!isLoading && (
          <div className="flex space-x-2 mb-6">
            <button
              onClick={() => setActiveSection("readme")}
              className={`flex items-center space-x-2 px-6 py-3 rounded-xl font-semibold transition-all ${
                activeSection === "readme"
                  ? "bg-gradient-to-r from-cyan-500 to-blue-600 text-white shadow-lg shadow-cyan-500/30"
                  : darkMode
                  ? "bg-gray-800 text-gray-300 hover:bg-gray-700 border border-cyan-500/20"
                  : "bg-white text-gray-700 hover:bg-gray-50 border border-gray-200"
              }`}
            >
              <FileText className="w-5 h-5" />
              <span>README</span>
            </button>
            <button
              onClick={() => setActiveSection("flowcharts")}
              className={`flex items-center space-x-2 px-6 py-3 rounded-xl font-semibold transition-all ${
                activeSection === "flowcharts"
                  ? "bg-gradient-to-r from-cyan-500 to-blue-600 text-white shadow-lg shadow-cyan-500/30"
                  : darkMode
                  ? "bg-gray-800 text-gray-300 hover:bg-gray-700 border border-cyan-500/20"
                  : "bg-white text-gray-700 hover:bg-gray-50 border border-gray-200"
              }`}
            >
              <Workflow className="w-5 h-5" />
              <span>Flowcharts</span>
              {flowcharts.length > 0 && (
                <span
                  className={`px-2 py-0.5 rounded-full text-xs ${
                    activeSection === "flowcharts"
                      ? "bg-white/20 text-white"
                      : darkMode
                      ? "bg-cyan-500/20 text-cyan-400"
                      : "bg-blue-100 text-blue-600"
                  }`}
                >
                  {flowcharts.length}
                </span>
              )}
            </button>
          </div>
        )}

        {/* Main Content */}
        {!isLoading && (
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
            <div className="lg:col-span-2">
              {activeSection === "readme" ? (
                /* README Editor/Preview */
                <div
                  className={`rounded-2xl overflow-hidden ${
                    darkMode
                      ? "bg-gray-900/50 border border-cyan-500/20"
                      : "bg-white border border-gray-200"
                  } shadow-2xl`}
                >
                  <div
                    className={`px-4 py-3 ${
                      darkMode
                        ? "bg-gray-800/50 border-b border-cyan-500/20"
                        : "bg-gradient-to-r from-gray-50 to-gray-100 border-b border-gray-200"
                    }`}
                  >
                    <div className="flex items-center justify-between">
                      <div className="flex space-x-2">
                        <button
                          onClick={() => setMode("edit")}
                          className={`flex items-center space-x-2 px-4 py-2 rounded-lg transition-all ${
                            mode === "edit"
                              ? "bg-gradient-to-r from-cyan-500 to-blue-600 text-white shadow-lg shadow-cyan-500/30"
                              : darkMode
                              ? "bg-gray-900 text-gray-300 hover:bg-gray-800 border border-cyan-500/20"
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
                              ? "bg-gradient-to-r from-cyan-500 to-blue-600 text-white shadow-lg shadow-cyan-500/30"
                              : darkMode
                              ? "bg-gray-900 text-gray-300 hover:bg-gray-800 border border-cyan-500/20"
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
                          className={`flex items-center space-x-2 px-4 py-2 rounded-lg transition-colors ${
                            darkMode
                              ? "bg-gray-900 text-gray-300 hover:bg-gray-800 border border-cyan-500/20"
                              : "bg-white text-gray-700 hover:bg-gray-50 border border-gray-200"
                          }`}
                        >
                          {copied ? (
                            <Check className="w-4 h-4 text-green-500" />
                          ) : (
                            <Copy className="w-4 h-4" />
                          )}
                          <span className="hidden sm:inline">
                            {copied ? "Copied!" : "Copy"}
                          </span>
                        </button>
                        <button
                          onClick={handleDownload}
                          className="flex items-center space-x-2 px-4 py-2 bg-gradient-to-r from-cyan-500 to-blue-600 text-white rounded-lg hover:from-cyan-600 hover:to-blue-700 transition-colors shadow-lg shadow-cyan-500/30"
                        >
                          <Download className="w-4 h-4" />
                          <span className="hidden sm:inline">Download</span>
                        </button>
                      </div>
                    </div>
                  </div>

                  <div className="p-6 min-h-[600px] max-h-[800px] overflow-y-auto relative">
                    {mode === "edit" ? (
                      <>
                        <textarea
                          ref={textareaRef}
                          value={markdown}
                          onChange={(e) => setMarkdown(e.target.value)}
                          onSelect={handleTextSelection}
                          onMouseUp={handleTextSelection}
                          onMouseMove={handleMouseMove}
                          onKeyUp={handleTextSelection}
                          className={`w-full h-full min-h-[550px] font-mono text-sm outline-none resize-none ${
                            darkMode
                              ? "bg-transparent text-gray-300"
                              : "bg-transparent"
                          }`}
                          placeholder="Write your README in markdown..."
                        />

                        {/* Selection Popup */}
                        {showPopup && highlightedText && (
                          <div
                            className={`absolute z-50 p-4 rounded-lg shadow-2xl ${
                              darkMode
                                ? "bg-gray-800 border border-cyan-500/30"
                                : "bg-white border border-gray-300"
                            }`}
                            style={{
                              top: popupPosition.top,
                              left: Math.min(popupPosition.left, 250),
                              minWidth: "280px",
                              maxWidth: "350px",
                            }}
                          >
                            <div className="flex items-center justify-between mb-3">
                              <span
                                className={`text-sm font-semibold ${
                                  darkMode ? "text-gray-200" : "text-gray-700"
                                }`}
                              >
                                Edit Selection
                              </span>
                              <button
                                onClick={handleCancel}
                                className={`p-1 rounded hover:bg-gray-200 ${
                                  darkMode
                                    ? "hover:bg-gray-700 text-gray-400"
                                    : ""
                                }`}
                              >
                                <X className="w-4 h-4" />
                              </button>
                            </div>

                            <textarea
                              value={instruction}
                              onChange={(e) => setInstruction(e.target.value)}
                              placeholder="Enter your instruction (e.g., 'Make it more concise')"
                              className={`w-full p-3 rounded-lg text-sm outline-none resize-none mb-3 ${
                                darkMode
                                  ? "bg-gray-900 border border-cyan-500/20 text-gray-300 placeholder-gray-500 focus:border-cyan-500"
                                  : "bg-gray-50 border border-gray-200 text-gray-700 placeholder-gray-400 focus:ring-2 focus:ring-blue-500"
                              }`}
                              rows={3}
                            />

                            <div className="flex space-x-2">
                              <button
                                onClick={handleRegenerate}
                                disabled={!instruction.trim() || isRegenerating}
                                className="flex-1 flex items-center justify-center space-x-2 px-4 py-2 bg-gradient-to-r from-cyan-500 to-blue-600 text-white rounded-lg font-medium hover:from-cyan-600 hover:to-blue-700 transition-all disabled:opacity-50 disabled:cursor-not-allowed shadow-lg shadow-cyan-500/30"
                              >
                                {isRegenerating ? (
                                  <>
                                    <Loader2 className="w-4 h-4 animate-spin" />
                                    <span>Regenerating...</span>
                                  </>
                                ) : (
                                  <>
                                    <RefreshCw className="w-4 h-4" />
                                    <span>Regenerate</span>
                                  </>
                                )}
                              </button>
                              <button
                                onClick={handleCancel}
                                disabled={isRegenerating}
                                className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                                  darkMode
                                    ? "bg-gray-700 text-gray-300 hover:bg-gray-600"
                                    : "bg-gray-200 text-gray-700 hover:bg-gray-300"
                                } disabled:opacity-50`}
                              >
                                Cancel
                              </button>
                            </div>
                          </div>
                        )}
                      </>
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
              ) : (
                /* Flowcharts Grid */
                <div
                  className={`rounded-2xl overflow-hidden ${
                    darkMode
                      ? "bg-gray-900/50 border border-cyan-500/20"
                      : "bg-white border border-gray-200"
                  } shadow-2xl`}
                >
                  <div
                    className={`px-6 py-4 ${
                      darkMode
                        ? "bg-gray-800/50 border-b border-cyan-500/20"
                        : "bg-gradient-to-r from-gray-50 to-gray-100 border-b border-gray-200"
                    }`}
                  >
                    <div className="flex items-center justify-between">
                      <div className="flex items-center space-x-3">
                        <Workflow
                          className={`w-5 h-5 ${
                            darkMode ? "text-cyan-400" : "text-blue-600"
                          }`}
                        />
                        <h3
                          className={`font-bold ${
                            darkMode ? "text-white" : "text-gray-900"
                          }`}
                        >
                          Generated Flowcharts
                        </h3>
                      </div>
                      <span
                        className={`text-sm ${
                          darkMode ? "text-gray-400" : "text-gray-600"
                        }`}
                      >
                        {flowcharts.length} diagrams
                      </span>
                    </div>
                  </div>

                  <div className="p-6">
                    {flowcharts.length === 0 ? (
                      <div className="text-center py-16">
                        <Workflow
                          className={`w-16 h-16 mx-auto mb-4 ${
                            darkMode ? "text-gray-600" : "text-gray-300"
                          }`}
                        />
                        <h4
                          className={`text-lg font-semibold mb-2 ${
                            darkMode ? "text-gray-400" : "text-gray-600"
                          }`}
                        >
                          No flowcharts yet
                        </h4>
                        <p
                          className={`text-sm ${
                            darkMode ? "text-gray-500" : "text-gray-500"
                          }`}
                        >
                          Generate a README to see flowcharts here
                        </p>
                      </div>
                    ) : (
                      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                        {flowcharts.map((flowchart) => {
                          const IconComponent = flowchart.icon;
                          return (
                            <button
                              key={flowchart.id}
                              onClick={() => openFlowchartModal(flowchart)}
                              className={`group p-5 rounded-xl text-left transition-all transform hover:-translate-y-1 ${
                                darkMode
                                  ? "bg-gray-800/50 border border-cyan-500/20 hover:border-cyan-500/50 hover:bg-gray-800"
                                  : "bg-gray-50 border border-gray-200 hover:border-blue-300 hover:bg-white hover:shadow-lg"
                              }`}
                            >
                              <div className="flex items-start justify-between mb-3">
                                <div
                                  className={`p-2.5 rounded-lg transition-colors ${
                                    darkMode
                                      ? "bg-gradient-to-br from-cyan-500/20 to-blue-500/20 group-hover:from-cyan-500/30 group-hover:to-blue-500/30"
                                      : "bg-gradient-to-br from-cyan-100 to-blue-100 group-hover:from-cyan-200 group-hover:to-blue-200"
                                  }`}
                                >
                                  <IconComponent
                                    className={`w-5 h-5 ${
                                      darkMode
                                        ? "text-cyan-400"
                                        : "text-cyan-600"
                                    }`}
                                  />
                                </div>
                                <ChevronRight
                                  className={`w-5 h-5 transition-transform group-hover:translate-x-1 ${
                                    darkMode
                                      ? "text-gray-500 group-hover:text-cyan-400"
                                      : "text-gray-400 group-hover:text-blue-600"
                                  }`}
                                />
                              </div>
                              <h4
                                className={`font-semibold mb-1 ${
                                  darkMode ? "text-white" : "text-gray-900"
                                }`}
                              >
                                {flowchart.name}
                              </h4>
                              <p
                                className={`text-sm line-clamp-2 ${
                                  darkMode ? "text-gray-400" : "text-gray-600"
                                }`}
                              >
                                {flowchart.description}
                              </p>
                            </button>
                          );
                        })}
                      </div>
                    )}
                  </div>
                </div>
              )}
            </div>

            {/* Sidebar */}
            <div className="space-y-6">
              {/* Tech Stack Card */}
              {hasGenerated && extractedFeatures?.tech_stack?.length > 0 && (
                <div
                  className={`rounded-xl p-6 ${
                    darkMode
                      ? "bg-gray-900/50 border border-cyan-500/20"
                      : "bg-white border border-gray-200"
                  } shadow-lg`}
                >
                  <h3
                    className={`text-lg font-bold mb-4 flex items-center ${
                      darkMode ? "text-white" : "text-gray-900"
                    }`}
                  >
                    <Code className="w-5 h-5 mr-2 text-cyan-400" />
                    Tech Stack
                  </h3>
                  <div className="flex flex-wrap gap-2">
                    {extractedFeatures.tech_stack.map((tech, idx) => (
                      <span
                        key={idx}
                        className={`px-3 py-1 rounded-full text-sm ${
                          darkMode
                            ? "bg-cyan-500/10 text-cyan-400 border border-cyan-500/20"
                            : "bg-cyan-50 text-cyan-700 border border-cyan-200"
                        }`}
                      >
                        {tech}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              {/* Languages Card */}
              {analytics.languages.length > 0 && (
                <div
                  className={`rounded-xl p-6 ${
                    darkMode
                      ? "bg-gray-900/50 border border-cyan-500/20"
                      : "bg-white border border-gray-200"
                  } shadow-lg`}
                >
                  <h3
                    className={`text-lg font-bold mb-4 flex items-center ${
                      darkMode ? "text-white" : "text-gray-900"
                    }`}
                  >
                    <Activity className="w-5 h-5 mr-2 text-cyan-400" />
                    Languages
                  </h3>
                  <div className="space-y-4">
                    {analytics.languages.map((lang, idx) => (
                      <div key={idx}>
                        <div className="flex justify-between mb-1.5">
                          <span
                            className={`text-sm font-medium ${
                              darkMode ? "text-gray-300" : "text-gray-700"
                            }`}
                          >
                            {lang.name}
                          </span>
                          <span
                            className={`text-sm font-bold ${
                              darkMode ? "text-cyan-400" : "text-blue-600"
                            }`}
                          >
                            {lang.percentage}%
                          </span>
                        </div>
                        <div
                          className={`h-2.5 rounded-full overflow-hidden ${
                            darkMode ? "bg-gray-700" : "bg-gray-200"
                          }`}
                        >
                          <div
                            className={`h-full bg-gradient-to-r ${lang.color} rounded-full transition-all duration-500`}
                            style={{ width: `${lang.percentage}%` }}
                          />
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Quick Actions Card */}
              <div
                className={`rounded-xl p-6 ${
                  darkMode
                    ? "bg-gradient-to-br from-cyan-500/10 to-blue-500/10 border border-cyan-500/20"
                    : "bg-gradient-to-br from-cyan-50 to-blue-50 border border-cyan-200"
                } shadow-lg`}
              >
                <h3
                  className={`text-lg font-bold mb-4 ${
                    darkMode ? "text-white" : "text-gray-900"
                  }`}
                >
                  Quick Actions
                </h3>
                <div className="space-y-3">
                  <button
                    onClick={handleDownload}
                    className={`w-full flex items-center space-x-3 px-4 py-3 rounded-lg transition-colors ${
                      darkMode
                        ? "bg-gray-800 hover:bg-gray-700 text-gray-300"
                        : "bg-white hover:bg-gray-50 text-gray-700 border border-gray-200"
                    }`}
                  >
                    <Download className="w-5 h-5 text-cyan-500" />
                    <span>Download README</span>
                  </button>
                  <button
                    onClick={handleCopy}
                    className={`w-full flex items-center space-x-3 px-4 py-3 rounded-lg transition-colors ${
                      darkMode
                        ? "bg-gray-800 hover:bg-gray-700 text-gray-300"
                        : "bg-white hover:bg-gray-50 text-gray-700 border border-gray-200"
                    }`}
                  >
                    <Copy className="w-5 h-5 text-cyan-500" />
                    <span>Copy to Clipboard</span>
                  </button>
                  <button
                    onClick={() => setShowInstructions(true)}
                    className={`w-full flex items-center space-x-3 px-4 py-3 rounded-lg transition-colors ${
                      darkMode
                        ? "bg-gray-800 hover:bg-gray-700 text-gray-300"
                        : "bg-white hover:bg-gray-50 text-gray-700 border border-gray-200"
                    }`}
                  >
                    <Terminal className="w-5 h-5 text-cyan-500" />
                    <span>Push to GitHub</span>
                  </button>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Flowchart Modal */}
      <FlowchartModal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        flowchart={selectedFlowchart}
        darkMode={darkMode}
      />

      {/* Instructions Modal */}
      <InstructionsModal
        isOpen={showInstructions}
        onClose={() => setShowInstructions(false)}
        darkMode={darkMode}
        onDownload={handleDownload}
      />
    </div>
  );
}

// Instructions Modal Component
function InstructionsModal({ isOpen, onClose, darkMode, onDownload }) {
  const [selectedOS, setSelectedOS] = useState("mac");
  const [copiedCommand, setCopiedCommand] = useState(null);

  if (!isOpen) return null;

  const osOptions = [
    { id: "mac", name: "macOS", icon: Apple },
    { id: "windows", name: "Windows", icon: Monitor },
    { id: "linux", name: "Linux", icon: Terminal },
  ];

  const instructions = {
    mac: [
      {
        step: 1,
        title: "Download or copy the README",
        description: "First, download the README.md file or copy its contents",
        command: null,
        action: "download",
      },
      {
        step: 2,
        title: "Navigate to your repository",
        description: "Open Terminal and navigate to your local repository",
        command: "cd /path/to/your/repository",
      },
      {
        step: 3,
        title: "Move the README file",
        description:
          "If downloaded, move it to your repo. Or create and paste:",
        command:
          "mv ~/Downloads/README.md ./README.md\n# Or create new file:\nnano README.md",
      },
      {
        step: 4,
        title: "Stage the changes",
        description: "Add the README file to git staging",
        command: "git add README.md",
      },
      {
        step: 5,
        title: "Commit the changes",
        description: "Create a commit with a descriptive message",
        command: 'git commit -m "docs: Add/Update README.md"',
      },
      {
        step: 6,
        title: "Push to GitHub",
        description: "Push your changes to the remote repository",
        command:
          "git push origin main\n# Or if your branch is 'master':\ngit push origin master",
      },
    ],
    windows: [
      {
        step: 1,
        title: "Download or copy the README",
        description: "First, download the README.md file or copy its contents",
        command: null,
        action: "download",
      },
      {
        step: 2,
        title: "Navigate to your repository",
        description:
          "Open PowerShell or Command Prompt and navigate to your repo",
        command: "cd C:\\path\\to\\your\\repository",
      },
      {
        step: 3,
        title: "Move the README file",
        description: "If downloaded, move it to your repo:",
        command:
          "move %USERPROFILE%\\Downloads\\README.md .\\README.md\n# Or in PowerShell:\nMove-Item ~\\Downloads\\README.md .\\README.md",
      },
      {
        step: 4,
        title: "Stage the changes",
        description: "Add the README file to git staging",
        command: "git add README.md",
      },
      {
        step: 5,
        title: "Commit the changes",
        description: "Create a commit with a descriptive message",
        command: 'git commit -m "docs: Add/Update README.md"',
      },
      {
        step: 6,
        title: "Push to GitHub",
        description: "Push your changes to the remote repository",
        command:
          "git push origin main\n# Or if your branch is 'master':\ngit push origin master",
      },
    ],
    linux: [
      {
        step: 1,
        title: "Download or copy the README",
        description: "First, download the README.md file or copy its contents",
        command: null,
        action: "download",
      },
      {
        step: 2,
        title: "Navigate to your repository",
        description: "Open terminal and navigate to your local repository",
        command: "cd /path/to/your/repository",
      },
      {
        step: 3,
        title: "Move the README file",
        description:
          "If downloaded, move it to your repo. Or create and paste:",
        command:
          "mv ~/Downloads/README.md ./README.md\n# Or create new file:\nvim README.md",
      },
      {
        step: 4,
        title: "Stage the changes",
        description: "Add the README file to git staging",
        command: "git add README.md",
      },
      {
        step: 5,
        title: "Commit the changes",
        description: "Create a commit with a descriptive message",
        command: 'git commit -m "docs: Add/Update README.md"',
      },
      {
        step: 6,
        title: "Push to GitHub",
        description: "Push your changes to the remote repository",
        command:
          "git push origin main\n# Or if your branch is 'master':\ngit push origin master",
      },
    ],
  };

  const copyCommand = (command, step) => {
    navigator.clipboard.writeText(
      command.replace(/\n#.*$/gm, "").split("\n")[0]
    );
    setCopiedCommand(step);
    setTimeout(() => setCopiedCommand(null), 2000);
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center">
      {/* Backdrop */}
      <div
        className="absolute inset-0 bg-black/70 backdrop-blur-sm"
        onClick={onClose}
      />

      {/* Modal */}
      <div
        className={`relative w-full max-w-2xl max-h-[85vh] mx-4 ${
          darkMode
            ? "bg-gray-900 border border-cyan-500/30"
            : "bg-white border border-gray-200"
        } rounded-2xl shadow-2xl flex flex-col overflow-hidden`}
      >
        {/* Header */}
        <div
          className={`flex items-center justify-between px-6 py-4 border-b ${
            darkMode
              ? "border-cyan-500/20 bg-gray-800/50"
              : "border-gray-200 bg-gray-50"
          }`}
        >
          <div className="flex items-center space-x-3">
            <div
              className={`p-2 rounded-lg ${
                darkMode
                  ? "bg-gradient-to-br from-cyan-500/20 to-blue-500/20"
                  : "bg-gradient-to-br from-cyan-100 to-blue-100"
              }`}
            >
              <GitBranch
                className={`w-5 h-5 ${
                  darkMode ? "text-cyan-400" : "text-cyan-600"
                }`}
              />
            </div>
            <div>
              <h3
                className={`text-lg font-bold ${
                  darkMode ? "text-white" : "text-gray-900"
                }`}
              >
                Push README to GitHub
              </h3>
              <p
                className={`text-sm ${
                  darkMode ? "text-gray-400" : "text-gray-600"
                }`}
              >
                Follow these steps to add the README to your repository
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className={`p-2 rounded-lg transition-colors ${
              darkMode
                ? "hover:bg-gray-700 text-gray-400 hover:text-white"
                : "hover:bg-gray-100 text-gray-600 hover:text-gray-900"
            }`}
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* OS Selection */}
        <div
          className={`px-6 py-3 border-b ${
            darkMode ? "border-cyan-500/20" : "border-gray-200"
          }`}
        >
          <div className="flex space-x-2">
            {osOptions.map((os) => {
              const IconComponent = os.icon;
              return (
                <button
                  key={os.id}
                  onClick={() => setSelectedOS(os.id)}
                  className={`flex items-center space-x-2 px-4 py-2 rounded-lg transition-all ${
                    selectedOS === os.id
                      ? "bg-gradient-to-r from-cyan-500 to-blue-600 text-white shadow-lg shadow-cyan-500/30"
                      : darkMode
                      ? "bg-gray-800 text-gray-300 hover:bg-gray-700 border border-cyan-500/20"
                      : "bg-gray-100 text-gray-700 hover:bg-gray-200"
                  }`}
                >
                  <IconComponent className="w-4 h-4" />
                  <span>{os.name}</span>
                </button>
              );
            })}
          </div>
        </div>

        {/* Instructions */}
        <div className="flex-1 overflow-y-auto p-6">
          <div className="space-y-4">
            {instructions[selectedOS].map((instruction) => (
              <div
                key={instruction.step}
                className={`p-4 rounded-xl ${
                  darkMode
                    ? "bg-gray-800/50 border border-cyan-500/10"
                    : "bg-gray-50 border border-gray-200"
                }`}
              >
                <div className="flex items-start space-x-3">
                  <div
                    className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold ${
                      darkMode
                        ? "bg-cyan-500/20 text-cyan-400"
                        : "bg-cyan-100 text-cyan-600"
                    }`}
                  >
                    {instruction.step}
                  </div>
                  <div className="flex-1">
                    <h4
                      className={`font-semibold mb-1 ${
                        darkMode ? "text-white" : "text-gray-900"
                      }`}
                    >
                      {instruction.title}
                    </h4>
                    <p
                      className={`text-sm mb-3 ${
                        darkMode ? "text-gray-400" : "text-gray-600"
                      }`}
                    >
                      {instruction.description}
                    </p>
                    {instruction.action === "download" ? (
                      <button
                        onClick={onDownload}
                        className="flex items-center space-x-2 px-4 py-2 bg-gradient-to-r from-cyan-500 to-blue-600 text-white rounded-lg hover:from-cyan-600 hover:to-blue-700 transition-colors text-sm"
                      >
                        <Download className="w-4 h-4" />
                        <span>Download README.md</span>
                      </button>
                    ) : instruction.command ? (
                      <div
                        className={`relative group rounded-lg overflow-hidden ${
                          darkMode ? "bg-gray-950" : "bg-gray-900"
                        }`}
                      >
                        <pre className="p-3 text-sm text-gray-300 overflow-x-auto">
                          <code>{instruction.command}</code>
                        </pre>
                        <button
                          onClick={() =>
                            copyCommand(instruction.command, instruction.step)
                          }
                          className={`absolute top-2 right-2 p-1.5 rounded-md transition-all ${
                            copiedCommand === instruction.step
                              ? "bg-green-500/20 text-green-400"
                              : "bg-gray-700 text-gray-400 hover:text-white opacity-0 group-hover:opacity-100"
                          }`}
                        >
                          {copiedCommand === instruction.step ? (
                            <Check className="w-4 h-4" />
                          ) : (
                            <Copy className="w-4 h-4" />
                          )}
                        </button>
                      </div>
                    ) : null}
                  </div>
                </div>
              </div>
            ))}
          </div>

          {/* Pro Tips */}
          <div
            className={`mt-6 p-4 rounded-xl ${
              darkMode
                ? "bg-yellow-500/10 border border-yellow-500/20"
                : "bg-yellow-50 border border-yellow-200"
            }`}
          >
            <h4
              className={`font-semibold mb-2 flex items-center ${
                darkMode ? "text-yellow-400" : "text-yellow-700"
              }`}
            >
              <Sparkles className="w-4 h-4 mr-2" />
              Pro Tips
            </h4>
            <ul
              className={`text-sm space-y-1 ${
                darkMode ? "text-yellow-300/80" : "text-yellow-800"
              }`}
            >
              <li>• Make sure you have Git installed and configured</li>
              <li>• Ensure you have push access to the repository</li>
              <li>
                • Use{" "}
                <code
                  className={`px-1 rounded ${
                    darkMode ? "bg-yellow-500/20" : "bg-yellow-200"
                  }`}
                >
                  git status
                </code>{" "}
                to check your changes before committing
              </li>
              <li>• If README.md already exists, this will overwrite it</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
}
