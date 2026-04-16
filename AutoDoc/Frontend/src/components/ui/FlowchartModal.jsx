import React, { useState, useEffect } from "react";
import {
  X,
  Eye,
  Code,
  Download,
  Copy,
  Check,
  Maximize2,
  Minimize2,
} from "lucide-react";
import { MermaidRenderer } from "./MermaidRenderer";

export function FlowchartModal({ isOpen, onClose, flowchart, darkMode }) {
  const [activeTab, setActiveTab] = useState("preview");
  const [copied, setCopied] = useState(false);
  const [isFullscreen, setIsFullscreen] = useState(false);

  useEffect(() => {
    if (isOpen) {
      document.body.style.overflow = "hidden";
    } else {
      document.body.style.overflow = "unset";
    }
    return () => {
      document.body.style.overflow = "unset";
    };
  }, [isOpen]);

  useEffect(() => {
    const handleEscape = (e) => {
      if (e.key === "Escape") {
        if (isFullscreen) {
          setIsFullscreen(false);
        } else {
          onClose();
        }
      }
    };
    window.addEventListener("keydown", handleEscape);
    return () => window.removeEventListener("keydown", handleEscape);
  }, [onClose, isFullscreen]);

  if (!isOpen || !flowchart) return null;

  const handleCopy = () => {
    navigator.clipboard.writeText(flowchart.code);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleDownload = (type) => {
    if (type === "mermaid") {
      const blob = new Blob([flowchart.code], { type: "text/plain" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `${flowchart.name.replace(/\s+/g, "_")}.mmd`;
      a.click();
      URL.revokeObjectURL(url);
    } else if (type === "svg") {
      const svgElement = document.querySelector(".mermaid-container svg");
      if (svgElement) {
        const svgData = new XMLSerializer().serializeToString(svgElement);
        const blob = new Blob([svgData], { type: "image/svg+xml" });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = `${flowchart.name.replace(/\s+/g, "_")}.svg`;
        a.click();
        URL.revokeObjectURL(url);
      }
    }
  };

  const modalSize = isFullscreen
    ? "fixed inset-4"
    : "w-full max-w-4xl max-h-[85vh]";

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center">
      {/* Backdrop */}
      <div
        className="absolute inset-0 bg-black/70 backdrop-blur-sm"
        onClick={onClose}
      />

      {/* Modal */}
      <div
        className={`relative ${modalSize} ${
          darkMode
            ? "bg-gray-900 border border-cyan-500/30"
            : "bg-white border border-gray-200"
        } rounded-2xl shadow-2xl flex flex-col overflow-hidden ${
          isFullscreen ? "" : "mx-4"
        }`}
      >
        {/* Header */}
        <div
          className={`flex items-center justify-between px-6 py-4 border-b ${
            darkMode
              ? "border-cyan-500/20 bg-gray-800/50"
              : "border-gray-200 bg-gray-50"
          }`}
        >
          <div className="flex items-center space-x-4">
            <div
              className={`p-2 rounded-lg ${
                darkMode
                  ? "bg-gradient-to-br from-cyan-500/20 to-blue-500/20"
                  : "bg-gradient-to-br from-cyan-100 to-blue-100"
              }`}
            >
              <Code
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
                {flowchart.name}
              </h3>
              <p
                className={`text-sm ${
                  darkMode ? "text-gray-400" : "text-gray-600"
                }`}
              >
                {flowchart.description || "Flowchart Diagram"}
              </p>
            </div>
          </div>

          <div className="flex items-center space-x-2">
            <button
              onClick={() => setIsFullscreen(!isFullscreen)}
              className={`p-2 rounded-lg transition-colors ${
                darkMode
                  ? "hover:bg-gray-700 text-gray-400 hover:text-white"
                  : "hover:bg-gray-100 text-gray-600 hover:text-gray-900"
              }`}
            >
              {isFullscreen ? (
                <Minimize2 className="w-5 h-5" />
              ) : (
                <Maximize2 className="w-5 h-5" />
              )}
            </button>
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
        </div>

        {/* Tabs */}
        <div
          className={`flex items-center justify-between px-6 py-3 border-b ${
            darkMode ? "border-cyan-500/20" : "border-gray-200"
          }`}
        >
          <div className="flex space-x-2">
            <button
              onClick={() => setActiveTab("preview")}
              className={`flex items-center space-x-2 px-4 py-2 rounded-lg transition-all ${
                activeTab === "preview"
                  ? "bg-gradient-to-r from-cyan-500 to-blue-600 text-white shadow-lg shadow-cyan-500/30"
                  : darkMode
                  ? "bg-gray-800 text-gray-300 hover:bg-gray-700 border border-cyan-500/20"
                  : "bg-gray-100 text-gray-700 hover:bg-gray-200"
              }`}
            >
              <Eye className="w-4 h-4" />
              <span>Preview</span>
            </button>
            <button
              onClick={() => setActiveTab("code")}
              className={`flex items-center space-x-2 px-4 py-2 rounded-lg transition-all ${
                activeTab === "code"
                  ? "bg-gradient-to-r from-cyan-500 to-blue-600 text-white shadow-lg shadow-cyan-500/30"
                  : darkMode
                  ? "bg-gray-800 text-gray-300 hover:bg-gray-700 border border-cyan-500/20"
                  : "bg-gray-100 text-gray-700 hover:bg-gray-200"
              }`}
            >
              <Code className="w-4 h-4" />
              <span>Mermaid Code</span>
            </button>
          </div>

          <div className="flex space-x-2">
            {activeTab === "code" && (
              <button
                onClick={handleCopy}
                className={`flex items-center space-x-2 px-3 py-2 rounded-lg transition-colors ${
                  darkMode
                    ? "bg-gray-800 text-gray-300 hover:bg-gray-700 border border-cyan-500/20"
                    : "bg-gray-100 text-gray-700 hover:bg-gray-200"
                }`}
              >
                {copied ? (
                  <Check className="w-4 h-4 text-green-500" />
                ) : (
                  <Copy className="w-4 h-4" />
                )}
                <span className="text-sm">{copied ? "Copied!" : "Copy"}</span>
              </button>
            )}
            <div className="relative group">
              <button className="flex items-center space-x-2 px-4 py-2 bg-gradient-to-r from-cyan-500 to-blue-600 text-white rounded-lg hover:from-cyan-600 hover:to-blue-700 transition-colors shadow-lg shadow-cyan-500/30">
                <Download className="w-4 h-4" />
                <span>Download</span>
              </button>
              <div
                className={`absolute right-0 mt-2 w-48 rounded-lg shadow-xl overflow-hidden opacity-0 invisible group-hover:opacity-100 group-hover:visible transition-all z-10 ${
                  darkMode
                    ? "bg-gray-800 border border-cyan-500/20"
                    : "bg-white border border-gray-200"
                }`}
              >
                <button
                  onClick={() => handleDownload("svg")}
                  className={`w-full px-4 py-3 text-left text-sm flex items-center space-x-2 transition-colors ${
                    darkMode
                      ? "hover:bg-gray-700 text-gray-300"
                      : "hover:bg-gray-50 text-gray-700"
                  }`}
                >
                  <span>📊</span>
                  <span>Download as SVG</span>
                </button>
                <button
                  onClick={() => handleDownload("mermaid")}
                  className={`w-full px-4 py-3 text-left text-sm flex items-center space-x-2 transition-colors ${
                    darkMode
                      ? "hover:bg-gray-700 text-gray-300"
                      : "hover:bg-gray-50 text-gray-700"
                  }`}
                >
                  <span>📝</span>
                  <span>Download as .mmd</span>
                </button>
              </div>
            </div>
          </div>
        </div>

        {/* Content */}
        <div className="flex-1 overflow-auto">
          {activeTab === "preview" ? (
            <div
              className={`h-full min-h-[400px] ${
                darkMode ? "bg-gray-950" : "bg-gray-50"
              }`}
            >
              <MermaidRenderer chart={flowchart.code} darkMode={darkMode} />
            </div>
          ) : (
            <div className="p-6">
              <pre
                className={`p-4 rounded-lg overflow-auto font-mono text-sm ${
                  darkMode
                    ? "bg-gray-950 text-gray-300 border border-cyan-500/20"
                    : "bg-gray-900 text-gray-100"
                }`}
              >
                <code>{flowchart.code}</code>
              </pre>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
