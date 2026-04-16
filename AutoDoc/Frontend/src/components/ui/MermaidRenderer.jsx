import React, { useEffect, useRef, useState } from "react";
import mermaid from "mermaid";

export function MermaidRenderer({ chart, darkMode }) {
  const containerRef = useRef(null);
  const [svg, setSvg] = useState("");
  const [error, setError] = useState(null);

  useEffect(() => {
    mermaid.initialize({
      startOnLoad: false,
      theme: darkMode ? "dark" : "default",
      securityLevel: "loose",
      flowchart: {
        useMaxWidth: true,
        htmlLabels: true,
        curve: "basis",
      },
    });
  }, [darkMode]);

  useEffect(() => {
    const renderChart = async () => {
      if (!chart) return;

      try {
        setError(null);
        const id = `mermaid-${Math.random().toString(36).substr(2, 9)}`;
        const { svg } = await mermaid.render(id, chart);
        setSvg(svg);
      } catch (err) {
        console.error("Mermaid rendering error:", err);
        setError("Failed to render diagram. Please check the Mermaid syntax.");
      }
    };

    renderChart();
  }, [chart, darkMode]);

  if (error) {
    return (
      <div className="flex items-center justify-center h-full p-8">
        <div className="text-center">
          <div className="text-red-400 mb-2">⚠️ Rendering Error</div>
          <p
            className={`text-sm ${
              darkMode ? "text-gray-400" : "text-gray-600"
            }`}
          >
            {error}
          </p>
        </div>
      </div>
    );
  }

  return (
    <div
      ref={containerRef}
      className="mermaid-container w-full h-full flex items-center justify-center overflow-auto p-4"
      dangerouslySetInnerHTML={{ __html: svg }}
    />
  );
}
