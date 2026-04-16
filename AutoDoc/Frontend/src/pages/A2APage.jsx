import React, { useState, useRef, useEffect, useCallback } from "react";
import {
  Bot,
  Send,
  Clock,
  ChevronRight,
  Loader2,
  Shield,
  Cpu,
  FileText,
  AlertTriangle,
  CheckCircle2,
  XCircle,
  ArrowRight,
  Sparkles,
  GitFork,
  BarChart3,
  RefreshCw,
} from "lucide-react";

// ─── CONSTANTS ───
const API = "http://localhost:8080";
const MAX_ROUNDS = 3;
const TIMER_MS = 120_000; // 2 minutes

// ─── Agent identities for display ───
const AGENT1 = {
  name: "Agent 1 — Generator",
  model: "Gemini 2.5 Flash",
  role: "MCP Tool: generate-docs / revise-docs",
  color: "cyan",
  icon: Cpu,
};
const AGENT2 = {
  name: "Agent 2 — Reviewer",
  model: "Groq Llama 3.3 70B",
  role: "MCP Tool: review-docs",
  color: "purple",
  icon: Shield,
};

// ─── Render markdown (simplified, reused from GeneratePage pattern) ───
function renderMd(text) {
  if (!text) return "";
  let h = text;
  h = h.replace(/```(\w*)\n([\s\S]*?)```/g, (_, lang, code) => {
    const clean = code.trim().replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    return `<pre class="bg-black/60 text-green-300 p-3 rounded-lg overflow-x-auto my-2 text-xs font-mono border border-white/10"><code>${clean}</code></pre>`;
  });
  h = h.replace(/`([^`\n]+)`/g, '<code class="bg-white/10 text-cyan-300 px-1.5 py-0.5 rounded text-xs font-mono">$1</code>');
  h = h.replace(/^#### (.*$)/gim, '<h4 class="text-sm font-bold mt-3 mb-1 text-gray-200">$1</h4>');
  h = h.replace(/^### (.*$)/gim, '<h3 class="text-base font-bold mt-4 mb-2 text-gray-200">$1</h3>');
  h = h.replace(/^## (.*$)/gim, '<h2 class="text-lg font-bold mt-5 mb-2 text-gray-100">$1</h2>');
  h = h.replace(/^# (.*$)/gim, '<h1 class="text-xl font-bold mt-3 mb-3 text-white">$1</h1>');
  h = h.replace(/\*\*([^*]+)\*\*/g, '<strong class="font-semibold text-cyan-300">$1</strong>');
  h = h.replace(/(?<!\*)\*([^*]+)\*(?!\*)/g, '<em class="italic text-gray-300">$1</em>');
  h = h.replace(/!\[([^\]]*)\]\(([^)]+)\)/g, '<img src="$2" alt="$1" class="max-w-full rounded my-2" />');
  h = h.replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2" target="_blank" class="text-cyan-400 underline hover:text-cyan-300">$1</a>');
  h = h.replace(/^[\-\*] (.*$)/gim, '<li class="ml-5 mb-0.5 list-disc text-gray-300 text-sm">$1</li>');
  h = h.replace(/^\d+\. (.*$)/gim, '<li class="ml-5 mb-0.5 list-decimal text-gray-300 text-sm">$1</li>');
  h = h.replace(/(<li class="ml-5 mb-0.5 list-disc[^>]*>.*?<\/li>\n?)+/g, '<ul class="my-2">$&</ul>');
  h = h.replace(/(<li class="ml-5 mb-0.5 list-decimal[^>]*>.*?<\/li>\n?)+/g, '<ol class="my-2">$&</ol>');
  h = h.replace(/^---$/gim, '<hr class="my-4 border-t border-white/10" />');
  h = h.replace(/^> (.*$)/gim, '<blockquote class="border-l-2 border-cyan-500/40 bg-white/5 pl-3 py-1 my-2 text-gray-400 text-sm italic">$1</blockquote>');
  h = h.replace(/\n\n/g, '</p><p class="mb-2 text-gray-300 text-sm leading-relaxed">');
  h = h.replace(/(?<!>)\n(?!<)/g, "<br />");
  return '<div class="text-gray-300 text-sm leading-relaxed">' + h + "</div>";
}

// ─── Timer Component ───
function CountdownTimer({ durationMs, onComplete, onContinue }) {
  const [remaining, setRemaining] = useState(durationMs);
  const [done, setDone] = useState(false);

  useEffect(() => {
    setRemaining(durationMs);
    setDone(false);
  }, [durationMs]);

  useEffect(() => {
    if (done) return;
    const interval = setInterval(() => {
      setRemaining((prev) => {
        if (prev <= 1000) {
          setDone(true);
          clearInterval(interval);
          return 0;
        }
        return prev - 1000;
      });
    }, 1000);
    return () => clearInterval(interval);
  }, [done, durationMs]);

  const mins = Math.floor(remaining / 60000);
  const secs = Math.floor((remaining % 60000) / 1000);
  const progress = 1 - remaining / durationMs;

  return (
    <div className="flex items-center justify-center gap-4 py-4">
      {/* Circular timer */}
      <div className="relative w-16 h-16">
        <svg className="w-16 h-16 -rotate-90" viewBox="0 0 64 64">
          <circle cx="32" cy="32" r="28" fill="none" stroke="rgba(255,255,255,0.08)" strokeWidth="3" />
          <circle
            cx="32" cy="32" r="28" fill="none"
            stroke="url(#timerGrad)" strokeWidth="3"
            strokeDasharray={`${progress * 175.93} 175.93`}
            strokeLinecap="round"
            className="transition-all duration-1000"
          />
          <defs>
            <linearGradient id="timerGrad" x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" stopColor="#06b6d4" />
              <stop offset="100%" stopColor="#a855f7" />
            </linearGradient>
          </defs>
        </svg>
        <div className="absolute inset-0 flex items-center justify-center">
          <span className="text-xs font-mono text-gray-300">
            {mins}:{secs.toString().padStart(2, "0")}
          </span>
        </div>
      </div>

      <div className="text-center">
        <p className="text-gray-400 text-xs mb-2">
          {done ? "Timer complete — ready to continue" : "Reviewing output..."}
        </p>
        <button
          onClick={() => { setDone(true); onContinue(); }}
          className={`px-5 py-2 rounded-xl font-medium text-sm flex items-center gap-2 mx-auto transition-all ${
            done
              ? "bg-gradient-to-r from-cyan-500 to-purple-600 text-white shadow-lg shadow-cyan-500/20 hover:shadow-cyan-500/40"
              : "bg-white/10 text-gray-300 hover:bg-white/15 border border-white/10"
          }`}
        >
          Continue <ChevronRight className="w-4 h-4" />
        </button>
      </div>
    </div>
  );
}

// ─── Score Bar ───
function ScoreBar({ label, score, max = 2, critical }) {
  return (
    <div className="flex items-center gap-2 text-xs">
      <span className={`w-24 ${critical ? "text-amber-400" : "text-gray-400"}`}>
        {label} {critical && "⚠"}
      </span>
      <div className="flex-1 h-1.5 bg-white/10 rounded-full overflow-hidden">
        <div
          className={`h-full rounded-full transition-all duration-700 ${
            score >= max ? "bg-green-500" : score > 0 ? "bg-amber-400" : "bg-red-500"
          }`}
          style={{ width: `${(score / max) * 100}%` }}
        />
      </div>
      <span className="text-gray-500 w-8 text-right">{score}/{max}</span>
    </div>
  );
}

// ─── Message Bubble ───
function ChatMessage({ agent, content, readme, review, index, total, isThinking }) {
  const isAgent1 = agent === "agent1";
  const agentInfo = isAgent1 ? AGENT1 : AGENT2;
  const AgentIcon = agentInfo.icon;

  // Lyrics-style opacity: last 3 messages full, rest fade
  const distFromEnd = total - 1 - index;
  const opacity = distFromEnd > 3 ? 0.3 : distFromEnd > 2 ? 0.5 : distFromEnd > 1 ? 0.7 : 1;

  return (
    <div
      className={`flex gap-3 ${isAgent1 ? "" : "flex-row-reverse"} transition-opacity duration-700`}
      style={{ opacity }}
    >
      {/* Avatar */}
      <div
        className={`flex-shrink-0 w-9 h-9 rounded-xl flex items-center justify-center ${
          isAgent1
            ? "bg-gradient-to-br from-cyan-500/20 to-blue-600/20 border border-cyan-500/30"
            : "bg-gradient-to-br from-purple-500/20 to-pink-600/20 border border-purple-500/30"
        }`}
      >
        <AgentIcon className={`w-4 h-4 ${isAgent1 ? "text-cyan-400" : "text-purple-400"} ${isThinking ? "animate-pulse" : ""}`} />
      </div>

      {/* Content */}
      <div className={`flex-1 max-w-[85%] ${isAgent1 ? "" : "text-right"}`}>
        {/* Agent label */}
        <div className={`flex items-center gap-2 mb-1 ${isAgent1 ? "" : "justify-end"}`}>
          <span className={`text-xs font-semibold ${isAgent1 ? "text-cyan-400" : "text-purple-400"}`}>
            {agentInfo.name}
          </span>
          <span className="text-[10px] text-gray-600 font-mono">{agentInfo.model}</span>
        </div>
        <div className="text-[10px] text-gray-600 mb-1.5 font-mono">{agentInfo.role}</div>

        {/* Message card */}
        <div
          className={`rounded-2xl p-4 backdrop-blur-xl border ${
            isAgent1
              ? "bg-white/[0.03] border-cyan-500/10 rounded-tl-sm"
              : "bg-white/[0.03] border-purple-500/10 rounded-tr-sm"
          }`}
        >
          {isThinking ? (
            <div className="flex items-center gap-2 text-gray-400 text-sm">
              <Loader2 className="w-4 h-4 animate-spin" />
              <span className="animate-pulse">Thinking...</span>
            </div>
          ) : (
            <div
              className={`text-sm ${isAgent1 ? "text-left" : "text-left"}`}
              dangerouslySetInnerHTML={{ __html: renderMd(content) }}
            />
          )}

          {/* Score card for Agent 2 reviews */}
          {review && !isThinking && (
            <div className="mt-3 pt-3 border-t border-white/5">
              <div className="flex items-center justify-between mb-3">
                <div className="flex items-center gap-2">
                  <BarChart3 className="w-4 h-4 text-purple-400" />
                  <span className="text-sm font-semibold text-white">{review.total_score}/10</span>
                </div>
                <span
                  className={`text-xs font-bold px-2 py-0.5 rounded-full ${
                    review.status === "APPROVED"
                      ? "bg-green-500/20 text-green-400 border border-green-500/30"
                      : "bg-red-500/20 text-red-400 border border-red-500/30"
                  }`}
                >
                  {review.status === "APPROVED" ? (
                    <span className="flex items-center gap-1"><CheckCircle2 className="w-3 h-3" /> APPROVED</span>
                  ) : (
                    <span className="flex items-center gap-1"><XCircle className="w-3 h-3" /> REJECTED</span>
                  )}
                </span>
              </div>
              <div className="space-y-1.5">
                <ScoreBar label="Overview" score={review.breakdown?.overview || 0} />
                <ScoreBar label="Installation" score={review.breakdown?.installation || 0} critical />
                <ScoreBar label="Usage" score={review.breakdown?.usage || 0} critical />
                <ScoreBar label="Structure" score={review.breakdown?.structure || 0} critical />
                <ScoreBar label="Extras" score={review.breakdown?.extras || 0} />
              </div>
            </div>
          )}
        </div>

        {/* Inline README preview */}
        {readme && !isThinking && (
          <div className="mt-2 rounded-xl bg-black/40 border border-white/5 backdrop-blur-xl overflow-hidden">
            <div className="flex items-center gap-2 px-3 py-2 border-b border-white/5 bg-white/[0.02]">
              <FileText className="w-3 h-3 text-cyan-400" />
              <span className="text-[10px] text-gray-500 font-mono">README.md</span>
              <span className="text-[10px] text-gray-600">({readme.length} chars)</span>
            </div>
            <div
              className="p-4 max-h-80 overflow-y-auto markdown-preview"
              dangerouslySetInnerHTML={{ __html: renderMd(readme) }}
            />
          </div>
        )}
      </div>
    </div>
  );
}

// ─── Main Page ───
export function A2APage({ darkMode }) {
  const [repoUrl, setRepoUrl] = useState("");
  const [messages, setMessages] = useState([]);
  const [currentReadme, setCurrentReadme] = useState("");
  const [features, setFeatures] = useState(null);
  const [phase, setPhase] = useState("idle"); // idle | generating | waiting | reviewing | revising | done
  const [round, setRound] = useState(0);
  const [error, setError] = useState(null);
  const [timerKey, setTimerKey] = useState(0);
  const [lastReview, setLastReview] = useState(null);
  const chatEndRef = useRef(null);

  // Auto-scroll chat
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, phase]);

  const addMessage = useCallback((agent, content, readme = null, review = null) => {
    setMessages((prev) => [...prev, { agent, content, readme, review, id: Date.now() }]);
  }, []);

  // ─── Phase A: Start generation ───
  const handleStart = async () => {
    if (!repoUrl.trim()) { setError("Enter a repository URL"); return; }
    setError(null);
    setMessages([]);
    setPhase("generating");
    setRound(1);
    setCurrentReadme("");
    setFeatures(null);
    setLastReview(null);

    // Show thinking bubble
    setMessages([{ agent: "agent1", content: "", isThinking: true, id: "think-1" }]);

    try {
      const res = await fetch(`${API}/api/a2a/start`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ repo_url: repoUrl }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || "Agent 1 failed");

      setFeatures(data.features);
      setCurrentReadme(data.readme);
      setMessages([]);
      addMessage("agent1", data.agent1_message, data.readme);
      setPhase("waiting");
      setTimerKey((k) => k + 1);
    } catch (e) {
      setError(e.message);
      setPhase("idle");
      setMessages([]);
    }
  };

  // ─── Phase B: Review ───
  const handleReview = async () => {
    setPhase("reviewing");
    setMessages((prev) => [...prev, { agent: "agent2", content: "", isThinking: true, id: `think-r-${round}` }]);

    try {
      const res = await fetch(`${API}/api/a2a/review`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ readme: currentReadme }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || "Agent 2 failed");

      // Remove thinking bubble, add real message
      setMessages((prev) => prev.filter((m) => !m.isThinking));
      addMessage("agent2", data.agent2_message, null, data);
      setLastReview(data);

      if (data.status === "APPROVED" || round >= MAX_ROUNDS) {
        setPhase("done");
      } else {
        setPhase("waiting");
        setTimerKey((k) => k + 1);
      }
    } catch (e) {
      setError(e.message);
      setPhase("done");
    }
  };

  // ─── Phase C: Revise ───
  const handleRevise = async () => {
    if (!lastReview) return;
    setPhase("revising");
    setRound((r) => r + 1);
    setMessages((prev) => [...prev, { agent: "agent1", content: "", isThinking: true, id: `think-rv-${round}` }]);

    try {
      const res = await fetch(`${API}/api/a2a/revise`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          features,
          readme: currentReadme,
          issues: lastReview.issues || [],
          suggestions: lastReview.suggestions || [],
        }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || "Agent 1 revision failed");

      setCurrentReadme(data.readme);
      setMessages((prev) => prev.filter((m) => !m.isThinking));
      addMessage("agent1", data.agent1_message, data.readme);
      setPhase("waiting");
      setTimerKey((k) => k + 1);
    } catch (e) {
      setError(e.message);
      setPhase("done");
    }
  };

  // Timer continue handler — determines next action
  const handleTimerContinue = () => {
    if (phase !== "waiting") return;
    // If last message was from Agent 1 → next is review
    const lastMsg = messages[messages.length - 1];
    if (lastMsg?.agent === "agent1") {
      handleReview();
    } else if (lastMsg?.agent === "agent2") {
      // Agent 2 just reviewed → revise if not done
      if (lastReview?.status !== "APPROVED" && round < MAX_ROUNDS) {
        handleRevise();
      } else {
        setPhase("done");
      }
    }
  };

  const isActive = phase !== "idle" && phase !== "done";

  return (
    <div className="min-h-screen py-6 px-4">
      <div className="max-w-4xl mx-auto">

        {/* Header */}
        <div className="flex items-center gap-3 mb-6">
          <div className="p-2.5 rounded-xl bg-gradient-to-br from-cyan-500 to-purple-600 shadow-lg shadow-purple-500/20">
            <Bot className="w-5 h-5 text-white" />
          </div>
          <div>
            <h1 className="text-2xl font-bold text-white">A2A — Agent to Agent</h1>
            <p className="text-xs text-gray-500">Multi-agent README generation & review pipeline via MCP Server tools</p>
          </div>
        </div>

        {/* MCP Tool Info Banner */}
        <div className="mb-4 p-3 rounded-xl bg-white/[0.02] border border-white/5 backdrop-blur-xl">
          <div className="flex flex-wrap gap-4 text-[10px] text-gray-500 font-mono">
            <span className="flex items-center gap-1">
              <span className="w-1.5 h-1.5 rounded-full bg-cyan-500"></span>
              MCP Tool: <span className="text-cyan-400">generate-docs</span> → Gemini 2.5 Flash
            </span>
            <span className="flex items-center gap-1">
              <span className="w-1.5 h-1.5 rounded-full bg-purple-500"></span>
              MCP Tool: <span className="text-purple-400">review-docs</span> → Groq Llama 3.3 70B
            </span>
            <span className="flex items-center gap-1">
              <span className="w-1.5 h-1.5 rounded-full bg-amber-500"></span>
              MCP Tool: <span className="text-amber-400">revise-docs</span> → Gemini 2.5 Flash
            </span>
          </div>
        </div>

        {/* URL Input */}
        <div className="mb-6 p-4 rounded-2xl bg-white/[0.03] border border-white/5 backdrop-blur-xl">
          <div className="flex gap-3">
            <div className="flex-1 relative">
              <div className="absolute inset-y-0 left-3 flex items-center pointer-events-none">
                <GitFork className="w-4 h-4 text-gray-600" />
              </div>
              <input
                type="text"
                placeholder="https://github.com/username/repository"
                value={repoUrl}
                onChange={(e) => setRepoUrl(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && !isActive && handleStart()}
                disabled={isActive}
                className="w-full pl-10 pr-4 py-3 rounded-xl bg-white/5 border border-white/10 text-white placeholder-gray-600 outline-none focus:border-cyan-500/40 transition-all text-sm disabled:opacity-40"
              />
            </div>
            <button
              onClick={handleStart}
              disabled={isActive}
              className="px-6 py-3 bg-gradient-to-r from-cyan-500 to-purple-600 text-white rounded-xl font-semibold text-sm hover:shadow-lg hover:shadow-cyan-500/20 transition-all disabled:opacity-40 disabled:cursor-not-allowed flex items-center gap-2"
            >
              {phase === "generating" ? (
                <><Loader2 className="w-4 h-4 animate-spin" /> Analyzing...</>
              ) : (
                <><Sparkles className="w-4 h-4" /> Start A2A</>
              )}
            </button>
          </div>
          {error && (
            <div className="mt-3 p-2.5 rounded-lg bg-red-500/10 border border-red-500/20 text-red-400 text-xs flex items-center gap-2">
              <AlertTriangle className="w-3.5 h-3.5 flex-shrink-0" /> {error}
            </div>
          )}
        </div>

        {/* Round indicator */}
        {round > 0 && (
          <div className="flex items-center justify-center gap-3 mb-4">
            {[1, 2, 3].map((r) => (
              <div key={r} className="flex items-center gap-1.5">
                <div
                  className={`w-7 h-7 rounded-lg flex items-center justify-center text-xs font-bold transition-all ${
                    r < round
                      ? "bg-green-500/20 text-green-400 border border-green-500/30"
                      : r === round
                      ? "bg-gradient-to-br from-cyan-500/30 to-purple-600/30 text-white border border-cyan-500/30"
                      : "bg-white/5 text-gray-600 border border-white/5"
                  }`}
                >
                  {r < round ? <CheckCircle2 className="w-3.5 h-3.5" /> : r}
                </div>
                {r < 3 && <ArrowRight className="w-3 h-3 text-gray-700" />}
              </div>
            ))}
            <span className="text-[10px] text-gray-600 ml-2">Round {round}/{MAX_ROUNDS}</span>
          </div>
        )}

        {/* Chat Timeline */}
        {messages.length > 0 && (
          <div className="space-y-4 mb-4">
            {messages.map((msg, i) => (
              <ChatMessage
                key={msg.id}
                agent={msg.agent}
                content={msg.content}
                readme={msg.readme}
                review={msg.review}
                index={i}
                total={messages.length}
                isThinking={msg.isThinking}
              />
            ))}
            <div ref={chatEndRef} />
          </div>
        )}

        {/* Timer between turns */}
        {phase === "waiting" && (
          <div className="rounded-2xl bg-white/[0.02] border border-white/5 backdrop-blur-xl mb-4">
            <CountdownTimer
              key={timerKey}
              durationMs={TIMER_MS}
              onComplete={handleTimerContinue}
              onContinue={handleTimerContinue}
            />
          </div>
        )}

        {/* Done State */}
        {phase === "done" && (
          <div className="rounded-2xl bg-white/[0.02] border border-white/5 backdrop-blur-xl p-6 text-center">
            {lastReview?.status === "APPROVED" ? (
              <div>
                <CheckCircle2 className="w-10 h-10 text-green-400 mx-auto mb-3" />
                <h3 className="text-lg font-bold text-white mb-1">README Approved!</h3>
                <p className="text-gray-400 text-sm mb-1">Score: {lastReview.total_score}/10 after {round} round(s)</p>
                <p className="text-gray-500 text-xs">
                  Pipeline: <span className="text-cyan-400 font-mono">generate-docs</span>
                  {round > 1 && <> → <span className="text-purple-400 font-mono">review-docs</span> → <span className="text-amber-400 font-mono">revise-docs</span></>}
                  {" "}→ <span className="text-purple-400 font-mono">review-docs</span> ✓
                </p>
              </div>
            ) : (
              <div>
                <AlertTriangle className="w-10 h-10 text-amber-400 mx-auto mb-3" />
                <h3 className="text-lg font-bold text-white mb-1">Review Loop Complete</h3>
                <p className="text-gray-400 text-sm mb-1">
                  Max {MAX_ROUNDS} rounds reached. Final Score: {lastReview?.total_score || "?"}/10
                </p>
              </div>
            )}

            <div className="flex justify-center gap-3 mt-4">
              <button
                onClick={() => {
                  if (currentReadme) {
                    const blob = new Blob([currentReadme], { type: "text/markdown" });
                    const url = URL.createObjectURL(blob);
                    const a = document.createElement("a");
                    a.href = url; a.download = "README.md"; a.click();
                    URL.revokeObjectURL(url);
                  }
                }}
                className="px-4 py-2 rounded-xl bg-white/5 border border-white/10 text-gray-300 text-sm hover:bg-white/10 transition-all"
              >
                Download README
              </button>
              <button
                onClick={() => { setPhase("idle"); setMessages([]); setRound(0); setError(null); setLastReview(null); }}
                className="px-4 py-2 rounded-xl bg-gradient-to-r from-cyan-500/20 to-purple-600/20 border border-cyan-500/20 text-cyan-300 text-sm hover:from-cyan-500/30 hover:to-purple-600/30 transition-all flex items-center gap-2"
              >
                <RefreshCw className="w-3.5 h-3.5" /> New Run
              </button>
            </div>
          </div>
        )}

        {/* Pipeline Legend */}
        {phase === "idle" && messages.length === 0 && (
          <div className="rounded-2xl bg-white/[0.02] border border-white/5 backdrop-blur-xl p-6">
            <h3 className="text-sm font-semibold text-gray-300 mb-4 flex items-center gap-2">
              <Sparkles className="w-4 h-4 text-cyan-400" /> How the A2A Pipeline Works
            </h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
              {[
                {
                  icon: Cpu, color: "cyan", title: "1. Generate",
                  desc: "Agent 1 (Gemini) analyzes the repo and generates a comprehensive README.",
                  tool: "generate-docs",
                },
                {
                  icon: Shield, color: "purple", title: "2. Review",
                  desc: "Agent 2 (Groq) evaluates the README against ACM/IEEE documentation standards.",
                  tool: "review-docs",
                },
                {
                  icon: RefreshCw, color: "amber", title: "3. Revise",
                  desc: "Agent 1 fixes issues from feedback. Loop repeats up to 3 times.",
                  tool: "revise-docs",
                },
              ].map((step) => (
                <div
                  key={step.title}
                  className="p-3 rounded-xl bg-white/[0.02] border border-white/5"
                >
                  <step.icon className={`w-5 h-5 text-${step.color}-400 mb-2`} />
                  <h4 className="text-sm font-semibold text-white mb-1">{step.title}</h4>
                  <p className="text-xs text-gray-500 mb-2">{step.desc}</p>
                  <span className="text-[10px] font-mono text-gray-600">
                    MCP Tool: <span className={`text-${step.color}-400`}>{step.tool}</span>
                  </span>
                </div>
              ))}
            </div>

            {/* MCP Architecture Diagram */}
            <div className="mt-4 p-3 rounded-xl bg-black/30 border border-white/5">
              <p className="text-[10px] text-gray-600 font-mono mb-2">MCP Server Architecture:</p>
              <pre className="text-[10px] text-gray-500 font-mono leading-relaxed">
{`┌─────────────────────────────────────────────────────────────┐
│  MCP Server (index.js)                                       │
│  ├── tools/                                                  │
│  │   ├── generateDocsTool.js  → controller → /api/a2a/start  │
│  │   ├── reviewDocsTool.js    → controller → /api/a2a/review │
│  │   └── reviseDocsTool.js    → controller → /api/a2a/revise │
│  ├── controllers/                                            │
│  │   └── docReviewController.js (HTTP bridge to Flask)       │
│  └── existing GitHub tools (create-repo, star-repo, etc.)    │
├─────────────────────────────────────────────────────────────┤
│  AutoDoc Backend (Flask — app.py)                            │
│  ├── agent_loop.py      → Gemini 2.5 Flash (Agent 1)        │
│  ├── evaluator_agent.py → Groq Llama 3.3 70B (Agent 2)      │
│  └── repo_extractor.py  → Git clone + code analysis         │
└─────────────────────────────────────────────────────────────┘`}
              </pre>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
