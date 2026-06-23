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
  ArrowDown,
  Sparkles,
  GitFork,
  BarChart3,
  RefreshCw,
  Wrench,
  Upload,
  ExternalLink,
  Zap,
  TrendingDown,
  Users,
  Activity,
} from "lucide-react";

// ─── CONSTANTS ───
const API = "http://localhost:8080";
const MAX_ROUNDS = 3;
const TIMER_MS = 120_000; // 2 minutes

// ─── Agent identities for display ───
const AGENT1 = {
  name: "Atlas",
  subtitle: "Documentation Architect",
  model: "Gemini 2.5 Flash",
  role: "MCP Tool: generate-docs / revise-docs",
  color: "cyan",
  icon: Cpu,
};
const AGENT2 = {
  name: "Nova",
  subtitle: "Senior Reviewer",
  model: "Groq Llama 3.3 70B",
  role: "MCP Tool: review-docs",
  color: "purple",
  icon: Shield,
};
const AGENT3 = {
  name: "Forge",
  subtitle: "GitHub Ops Agent",
  model: "Groq Llama 3.3 70B",
  role: "MCP Tool: validate-repo / push-readme",
  color: "emerald",
  icon: Wrench,
};

// ─── Render markdown (simplified) ───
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

// ─── Agent Handoff Arrow ───
function AgentHandoff({ from, to, label }) {
  const fromAgent = from === "agent1" ? AGENT1 : from === "agent2" ? AGENT2 : AGENT3;
  const toAgent = to === "agent1" ? AGENT1 : to === "agent2" ? AGENT2 : AGENT3;
  const fromColor = from === "agent1" ? "cyan" : from === "agent2" ? "purple" : "emerald";
  const toColor = to === "agent1" ? "cyan" : to === "agent2" ? "purple" : "emerald";

  return (
    <div className="flex items-center justify-center gap-2 py-2 animate-fadeIn">
      <div className="h-px flex-1 bg-gradient-to-r from-transparent via-white/10 to-transparent" />
      <div className="flex items-center gap-1.5 px-3 py-1 rounded-full bg-white/[0.03] border border-white/5">
        <span className={`text-[10px] font-semibold text-${fromColor}-400`}>{fromAgent.name}</span>
        <ArrowRight className="w-3 h-3 text-gray-600 animate-pulse" />
        <span className={`text-[10px] font-semibold text-${toColor}-400`}>{toAgent.name}</span>
        {label && <span className="text-[9px] text-gray-600 ml-1">· {label}</span>}
      </div>
      <div className="h-px flex-1 bg-gradient-to-r from-transparent via-white/10 to-transparent" />
    </div>
  );
}

// ─── Micro Status Message ───
function MicroStatus({ agent, text, icon: Icon }) {
  const agentConfig = agent === "agent1" ? AGENT1 : agent === "agent2" ? AGENT2 : AGENT3;
  const color = agent === "agent1" ? "cyan" : agent === "agent2" ? "purple" : "emerald";
  return (
    <div className="flex items-center justify-center gap-2 py-1.5 animate-fadeIn">
      <Activity className={`w-3 h-3 text-${color}-400 animate-pulse`} />
      <span className={`text-[10px] text-${color}-400 font-medium`}>{agentConfig.name}</span>
      <span className="text-[10px] text-gray-600">{text}</span>
      {Icon && <Icon className="w-3 h-3 text-gray-600" />}
    </div>
  );
}

// ─── Agent Color Map ───
function getAgentConfig(agent) {
  if (agent === "agent1") return AGENT1;
  if (agent === "agent2") return AGENT2;
  if (agent === "agent3") return AGENT3;
  return AGENT1;
}

function getAgentColors(agent) {
  if (agent === "agent1") return {
    bg: "bg-gradient-to-br from-cyan-500/20 to-blue-600/20 border border-cyan-500/30",
    text: "text-cyan-400",
    card: "bg-white/[0.03] border-cyan-500/10 rounded-tl-sm",
  };
  if (agent === "agent2") return {
    bg: "bg-gradient-to-br from-purple-500/20 to-pink-600/20 border border-purple-500/30",
    text: "text-purple-400",
    card: "bg-white/[0.03] border-purple-500/10 rounded-tr-sm",
  };
  return {
    bg: "bg-gradient-to-br from-emerald-500/20 to-green-600/20 border border-emerald-500/30",
    text: "text-emerald-400",
    card: "bg-white/[0.03] border-emerald-500/10 rounded-tl-sm",
  };
}

// ─── Message Bubble ───
function ChatMessage({ agent, content, readme, review, index, total, isThinking, mcpTool, decisions, wordCountDiff }) {
  const agentInfo = getAgentConfig(agent);
  const colors = getAgentColors(agent);
  const AgentIcon = agentInfo.icon;
  const isRight = agent === "agent2";

  const distFromEnd = total - 1 - index;
  const opacity = distFromEnd > 3 ? 0.3 : distFromEnd > 2 ? 0.5 : distFromEnd > 1 ? 0.7 : 1;

  return (
    <div
      className={`flex gap-3 ${isRight ? "flex-row-reverse" : ""} transition-opacity duration-700`}
      style={{ opacity }}
    >
      {/* Avatar */}
      <div className={`flex-shrink-0 w-9 h-9 rounded-xl flex items-center justify-center ${colors.bg}`}>
        <AgentIcon className={`w-4 h-4 ${colors.text} ${isThinking ? "animate-pulse" : ""}`} />
      </div>

      {/* Content */}
      <div className={`flex-1 max-w-[85%] ${isRight ? "text-right" : ""}`}>
        <div className={`flex items-center gap-2 mb-1 ${isRight ? "justify-end" : ""}`}>
          <span className={`text-xs font-semibold ${colors.text}`}>{agentInfo.name}</span>
          <span className="text-[10px] text-gray-600">·</span>
          <span className="text-[10px] text-gray-600">{agentInfo.subtitle}</span>
          <span className="text-[10px] text-gray-700 font-mono ml-1">{agentInfo.model}</span>
        </div>
        <div className="text-[10px] text-gray-600 mb-1.5 font-mono">
          {mcpTool ? `MCP Tool: ${mcpTool}` : agentInfo.role}
        </div>

        {/* Message card */}
        <div className={`rounded-2xl p-4 backdrop-blur-xl border ${colors.card}`}>
          {isThinking ? (
            <div className="flex items-center gap-2 text-gray-400 text-sm">
              <Loader2 className="w-4 h-4 animate-spin" />
              <span className="animate-pulse">Thinking...</span>
            </div>
          ) : (
            <div
              className="text-sm text-left"
              dangerouslySetInnerHTML={{ __html: renderMd(content) }}
            />
          )}

          {/* Atlas's autonomous decisions (shown after revision) */}
          {decisions && decisions.length > 0 && !isThinking && (
            <div className="mt-2 pt-2 border-t border-white/5">
              <p className="text-[10px] text-cyan-400 font-semibold mb-1 flex items-center gap-1">
                <Zap className="w-3 h-3" /> Autonomous Decisions
              </p>
              {decisions.map((d, i) => (
                <p key={i} className="text-[10px] text-gray-500">• {d}</p>
              ))}
            </div>
          )}

          {/* Word count diff badge */}
          {wordCountDiff && !isThinking && (
            <div className="mt-2 pt-2 border-t border-white/5 flex items-center gap-2">
              <TrendingDown className="w-3 h-3 text-green-400" />
              <span className="text-[10px] text-green-400 font-mono">{wordCountDiff}</span>
            </div>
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
                    <span className="flex items-center gap-1"><XCircle className="w-3 h-3" /> NEEDS REVISION</span>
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
              {review.smart_cuts && review.smart_cuts.length > 0 && (
                <div className="mt-2 pt-2 border-t border-white/5">
                  <p className="text-[10px] text-amber-400 font-semibold mb-1">Smart Cuts Suggested:</p>
                  {review.smart_cuts.map((cut, i) => (
                    <p key={i} className="text-[10px] text-gray-500">• {cut}</p>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>

        {/* Inline README preview */}
        {readme && !isThinking && (
          <div className="mt-2 rounded-xl bg-black/40 border border-white/5 backdrop-blur-xl overflow-hidden">
            <div className="flex items-center gap-2 px-3 py-2 border-b border-white/5 bg-white/[0.02]">
              <FileText className="w-3 h-3 text-cyan-400" />
              <span className="text-[10px] text-gray-500 font-mono">README.md</span>
              <span className="text-[10px] text-gray-600">({readme.length} chars · ~{readme.split(/\s+/).length} words)</span>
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

// ─── Agent Collaboration Summary ───
function CollaborationSummary({ round, lastReview, currentReadme, wordHistory }) {
  return (
    <div className="mt-4 p-4 rounded-xl bg-white/[0.02] border border-white/5">
      <div className="flex items-center gap-2 mb-3">
        <Users className="w-4 h-4 text-cyan-400" />
        <span className="text-sm font-semibold text-white">Agent Collaboration Summary</span>
      </div>
      <div className="grid grid-cols-3 gap-3">
        {/* Atlas */}
        <div className="p-2.5 rounded-lg bg-cyan-500/5 border border-cyan-500/10">
          <div className="flex items-center gap-1.5 mb-1.5">
            <Cpu className="w-3.5 h-3.5 text-cyan-400" />
            <span className="text-[11px] font-semibold text-cyan-400">Atlas</span>
          </div>
          <p className="text-[10px] text-gray-500">Generated {round} draft(s)</p>
          <p className="text-[10px] text-gray-500">Self-critiqued & trimmed</p>
          {wordHistory && wordHistory.length > 1 && (
            <p className="text-[10px] text-green-400 mt-1">
              {wordHistory[0]} → {wordHistory[wordHistory.length - 1]} words
            </p>
          )}
        </div>
        {/* Nova */}
        <div className="p-2.5 rounded-lg bg-purple-500/5 border border-purple-500/10">
          <div className="flex items-center gap-1.5 mb-1.5">
            <Shield className="w-3.5 h-3.5 text-purple-400" />
            <span className="text-[11px] font-semibold text-purple-400">Nova</span>
          </div>
          <p className="text-[10px] text-gray-500">Reviewed {round} time(s)</p>
          <p className="text-[10px] text-gray-500">Score: {lastReview?.total_score || "?"}/10</p>
          <p className="text-[10px] text-gray-500">
            {lastReview?.smart_cuts?.length || 0} smart cuts
          </p>
        </div>
        {/* Forge */}
        <div className="p-2.5 rounded-lg bg-emerald-500/5 border border-emerald-500/10">
          <div className="flex items-center gap-1.5 mb-1.5">
            <Wrench className="w-3.5 h-3.5 text-emerald-400" />
            <span className="text-[11px] font-semibold text-emerald-400">Forge</span>
          </div>
          <p className="text-[10px] text-gray-500">Ready to deploy</p>
          <p className="text-[10px] text-gray-500">Pre-push scan</p>
          <p className="text-[10px] text-gray-500">Smart commit msg</p>
        </div>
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
  const [phase, setPhase] = useState("idle"); // idle | generating | waiting | reviewing | revising | pushing | done
  const [round, setRound] = useState(0);
  const [error, setError] = useState(null);
  const [timerKey, setTimerKey] = useState(0);
  const [lastReview, setLastReview] = useState(null);
  const [pushTarget, setPushTarget] = useState({ owner: "", repo: "" });
  const [showPush, setShowPush] = useState(false);
  const [microStatus, setMicroStatus] = useState(null);
  const [wordHistory, setWordHistory] = useState([]);
  const chatEndRef = useRef(null);

  // Auto-scroll chat
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, phase, microStatus]);

  const addMessage = useCallback((agent, content, readme = null, review = null, mcpTool = null, extra = {}) => {
    setMessages((prev) => [...prev, { agent, content, readme, review, mcpTool, ...extra, id: Date.now() + Math.random() }]);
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
    setShowPush(false);
    setWordHistory([]);

    // Show micro-status: Atlas is working
    setMicroStatus({ agent: "agent1", text: "is cloning and analyzing the repository..." });
    setMessages([{ agent: "agent1", content: "", isThinking: true, id: "think-1", mcpTool: "generate-docs" }]);

    try {
      const res = await fetch(`${API}/api/a2a/start`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ repo_url: repoUrl }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || "Agent 1 failed");

      setMicroStatus(null);
      setFeatures(data.features);
      setCurrentReadme(data.readme);
      const wc = data.readme.split(/\s+/).length;
      setWordHistory([wc]);
      setMessages([]);
      addMessage("agent1", data.chat_message || data.agent1_message, data.readme, null, "generate-docs");
      setPhase("waiting");
      setTimerKey((k) => k + 1);
    } catch (e) {
      setMicroStatus(null);
      setError(e.message);
      setPhase("idle");
      setMessages([]);
    }
  };

  // ─── Phase B: Review ───
  const handleReview = async () => {
    setPhase("reviewing");
    setMicroStatus({ agent: "agent2", text: "is reading and evaluating the README..." });

    // Add handoff arrow + thinking
    setMessages((prev) => [
      ...prev,
      { type: "handoff", from: "agent1", to: "agent2", label: "Handing off for review", id: `handoff-r-${round}` },
      { agent: "agent2", content: "", isThinking: true, id: `think-r-${round}`, mcpTool: "review-docs" },
    ]);

    try {
      const res = await fetch(`${API}/api/a2a/review`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ readme: currentReadme }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || "Agent 2 failed");

      setMicroStatus(null);
      setMessages((prev) => prev.filter((m) => !m.isThinking));
      addMessage("agent2", data.chat_message || data.agent2_message, null, data, "review-docs");
      setLastReview(data);

      if (data.status === "APPROVED" || round >= MAX_ROUNDS) {
        setPhase("done");
      } else {
        setPhase("waiting");
        setTimerKey((k) => k + 1);
      }
    } catch (e) {
      setMicroStatus(null);
      setError(e.message);
      setPhase("done");
    }
  };

  // ─── Phase C: Revise ───
  const handleRevise = async () => {
    if (!lastReview) return;
    setPhase("revising");
    setRound((r) => r + 1);
    setMicroStatus({ agent: "agent1", text: "is reading Nova's feedback and revising..." });

    const prevWordCount = currentReadme.split(/\s+/).length;

    // Add handoff arrow + thinking
    setMessages((prev) => [
      ...prev,
      { type: "handoff", from: "agent2", to: "agent1", label: "Feedback for revision", id: `handoff-rv-${round}` },
      { agent: "agent1", content: "", isThinking: true, id: `think-rv-${round}`, mcpTool: "revise-docs" },
    ]);

    try {
      const res = await fetch(`${API}/api/a2a/revise`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          features,
          readme: currentReadme,
          issues: lastReview.issues || [],
          suggestions: lastReview.suggestions || [],
          smart_cuts: lastReview.smart_cuts || [],
        }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || "Agent 1 revision failed");

      setMicroStatus(null);
      setCurrentReadme(data.readme);
      const newWordCount = data.readme.split(/\s+/).length;
      setWordHistory(prev => [...prev, newWordCount]);
      const diff = prevWordCount - newWordCount;
      const wordCountDiff = diff > 0 ? `${prevWordCount} → ${newWordCount} words (−${diff})` : `${prevWordCount} → ${newWordCount} words (+${Math.abs(diff)})`;

      setMessages((prev) => prev.filter((m) => !m.isThinking));
      addMessage("agent1", data.chat_message || data.agent1_message, data.readme, null, "revise-docs", {
        decisions: data.decisions || [],
        wordCountDiff,
      });
      setPhase("waiting");
      setTimerKey((k) => k + 1);
    } catch (e) {
      setMicroStatus(null);
      setError(e.message);
      setPhase("done");
    }
  };

  // ─── Phase D: Push to GitHub (Forge) ───
  const handlePush = async () => {
    if (!pushTarget.owner.trim() || !pushTarget.repo.trim()) {
      setError("Enter owner and repo name");
      return;
    }
    setError(null);
    setPhase("pushing");
    setShowPush(false);

    // Add handoff from team to Forge
    setMicroStatus({ agent: "agent3", text: "is validating repo access and preparing deploy..." });
    setMessages((prev) => [
      ...prev,
      { type: "handoff", from: "agent1", to: "agent3", label: "Approved README → Deploy", id: "handoff-forge" },
      { agent: "agent3", content: "", isThinking: true, id: "think-forge-1", mcpTool: "validate-repo" },
    ]);

    try {
      const res = await fetch(`${API}/api/a2a/push`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          owner: pushTarget.owner,
          repo: pushTarget.repo,
          readme: currentReadme,
          rounds: round,
          score: lastReview?.total_score || 8,
        }),
      });
      const data = await res.json();

      setMicroStatus(null);
      // Remove thinking bubble
      setMessages((prev) => prev.filter((m) => !m.isThinking));

      // Add Forge's step-by-step messages
      if (data.steps) {
        for (const step of data.steps) {
          const toolMap = { validate: "validate-repo", pre_push_scan: "validate-repo", prepare: "push-readme", push: "push-readme", complete: "push-readme", error: "push-readme" };
          addMessage("agent3", step.chat_message, null, null, toolMap[step.step] || "push-readme");
          // Small visual delay between messages
          await new Promise(r => setTimeout(r, 400));
        }
      } else {
        addMessage("agent3", data.error || "Push completed.", null, null, "push-readme");
      }

      setPhase("done");
    } catch (e) {
      setMicroStatus(null);
      setMessages((prev) => prev.filter((m) => !m.isThinking));
      addMessage("agent3", `Push failed: ${e.message}. Check your GITHUB_TOKEN in the backend .env file.`, null, null, "push-readme");
      setError(e.message);
      setPhase("done");
    }
  };

  // Timer continue handler
  const handleTimerContinue = () => {
    if (phase !== "waiting") return;
    const lastMsg = messages.filter(m => !m.type)[messages.filter(m => !m.type).length - 1];
    if (lastMsg?.agent === "agent1") {
      handleReview();
    } else if (lastMsg?.agent === "agent2") {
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
            <p className="text-xs text-gray-500">3 autonomous agents · 5 MCP tools · collaborative README pipeline</p>
          </div>
        </div>

        {/* MCP Tool Info Banner — All 5 tools across 3 agents */}
        <div className="mb-4 p-3 rounded-xl bg-white/[0.02] border border-white/5 backdrop-blur-xl">
          <div className="flex flex-wrap gap-3 text-[10px] text-gray-500 font-mono">
            <span className="flex items-center gap-1">
              <span className="w-1.5 h-1.5 rounded-full bg-cyan-500"></span>
              <span className="text-cyan-400">generate-docs</span> → Atlas
            </span>
            <span className="flex items-center gap-1">
              <span className="w-1.5 h-1.5 rounded-full bg-purple-500"></span>
              <span className="text-purple-400">review-docs</span> → Nova
            </span>
            <span className="flex items-center gap-1">
              <span className="w-1.5 h-1.5 rounded-full bg-amber-500"></span>
              <span className="text-amber-400">revise-docs</span> → Atlas
            </span>
            <span className="flex items-center gap-1">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-500"></span>
              <span className="text-emerald-400">validate-repo</span> → Forge
            </span>
            <span className="flex items-center gap-1">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-500"></span>
              <span className="text-emerald-400">push-readme</span> → Forge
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

        {/* Micro Status */}
        {microStatus && (
          <MicroStatus agent={microStatus.agent} text={microStatus.text} />
        )}

        {/* Chat Timeline */}
        {messages.length > 0 && (
          <div className="space-y-3 mb-4">
            {messages.map((msg, i) => {
              // Render handoff arrows
              if (msg.type === "handoff") {
                return <AgentHandoff key={msg.id} from={msg.from} to={msg.to} label={msg.label} />;
              }
              return (
                <ChatMessage
                  key={msg.id}
                  agent={msg.agent}
                  content={msg.content}
                  readme={msg.readme}
                  review={msg.review}
                  index={i}
                  total={messages.length}
                  isThinking={msg.isThinking}
                  mcpTool={msg.mcpTool}
                  decisions={msg.decisions}
                  wordCountDiff={msg.wordCountDiff}
                />
              );
            })}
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
                <p className="text-gray-500 text-xs mb-1">
                  ~{currentReadme.split(/\s+/).length} words · {currentReadme.length} chars
                </p>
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

            {/* Agent Collaboration Summary */}
            <CollaborationSummary round={round} lastReview={lastReview} currentReadme={currentReadme} wordHistory={wordHistory} />

            {/* Push to GitHub section */}
            {showPush && (
              <div className="mt-4 p-4 rounded-xl bg-white/[0.02] border border-emerald-500/20 text-left">
                <div className="flex items-center gap-2 mb-3">
                  <Wrench className="w-4 h-4 text-emerald-400" />
                  <span className="text-sm font-semibold text-emerald-400">Forge — Push to GitHub</span>
                  <span className="text-[10px] text-gray-600 font-mono">MCP: validate-repo → push-readme</span>
                </div>
                <div className="flex gap-2 mb-3">
                  <input
                    type="text"
                    placeholder="owner (e.g. octocat)"
                    value={pushTarget.owner}
                    onChange={(e) => setPushTarget(p => ({ ...p, owner: e.target.value }))}
                    className="flex-1 px-3 py-2 rounded-lg bg-white/5 border border-white/10 text-white placeholder-gray-600 outline-none focus:border-emerald-500/40 text-xs"
                  />
                  <span className="text-gray-600 self-center">/</span>
                  <input
                    type="text"
                    placeholder="repo"
                    value={pushTarget.repo}
                    onChange={(e) => setPushTarget(p => ({ ...p, repo: e.target.value }))}
                    className="flex-1 px-3 py-2 rounded-lg bg-white/5 border border-white/10 text-white placeholder-gray-600 outline-none focus:border-emerald-500/40 text-xs"
                  />
                </div>
                <button
                  onClick={handlePush}
                  className="w-full px-4 py-2.5 rounded-xl bg-gradient-to-r from-emerald-500 to-green-600 text-white font-semibold text-sm hover:shadow-lg hover:shadow-emerald-500/20 transition-all flex items-center justify-center gap-2"
                >
                  <Upload className="w-4 h-4" /> Deploy README via Forge
                </button>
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
              {!showPush && (
                <button
                  onClick={() => setShowPush(true)}
                  className="px-4 py-2 rounded-xl bg-gradient-to-r from-emerald-500/20 to-green-600/20 border border-emerald-500/20 text-emerald-300 text-sm hover:from-emerald-500/30 hover:to-green-600/30 transition-all flex items-center gap-2"
                >
                  <Upload className="w-3.5 h-3.5" /> Push to GitHub
                </button>
              )}
              <button
                onClick={() => { setPhase("idle"); setMessages([]); setRound(0); setError(null); setLastReview(null); setShowPush(false); setWordHistory([]); setMicroStatus(null); }}
                className="px-4 py-2 rounded-xl bg-gradient-to-r from-cyan-500/20 to-purple-600/20 border border-cyan-500/20 text-cyan-300 text-sm hover:from-cyan-500/30 hover:to-purple-600/30 transition-all flex items-center gap-2"
              >
                <RefreshCw className="w-3.5 h-3.5" /> New Run
              </button>
            </div>
          </div>
        )}

        {/* Pushing State */}
        {phase === "pushing" && (
          <div className="rounded-2xl bg-white/[0.02] border border-emerald-500/10 backdrop-blur-xl p-6 text-center mb-4">
            <Loader2 className="w-8 h-8 text-emerald-400 animate-spin mx-auto mb-3" />
            <p className="text-sm text-gray-300">Forge is deploying your README...</p>
            <p className="text-[10px] text-gray-600 font-mono mt-1">validate-repo → pre-push scan → push-readme</p>
          </div>
        )}

        {/* Pipeline Legend (idle state) */}
        {phase === "idle" && messages.length === 0 && (
          <div className="rounded-2xl bg-white/[0.02] border border-white/5 backdrop-blur-xl p-6">
            <h3 className="text-sm font-semibold text-gray-300 mb-4 flex items-center gap-2">
              <Sparkles className="w-4 h-4 text-cyan-400" /> How the A2A Pipeline Works — 3 Autonomous Agents
            </h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-3 mb-4">
              {[
                {
                  icon: Cpu, color: "cyan", title: "Atlas — Generate",
                  desc: "Analyzes the repo, extracts features, generates a README, then self-critiques and autonomously trims before handing off.",
                  tools: ["generate-docs", "revise-docs"],
                  model: "Gemini 2.5 Flash",
                  autonomous: "Self-critique, smart trimming"
                },
                {
                  icon: Shield, color: "purple", title: "Nova — Review",
                  desc: "Evaluates contextually — makes autonomous judgements about quality, not just checkbox scoring. Suggests smart cuts with reasoning.",
                  tools: ["review-docs"],
                  model: "Groq Llama 3.3 70B",
                  autonomous: "Contextual evaluation"
                },
                {
                  icon: Wrench, color: "emerald", title: "Forge — Deploy",
                  desc: "Validates repo access, runs pre-push content scan, generates smart commit messages, pushes to GitHub.",
                  tools: ["validate-repo", "push-readme"],
                  model: "Groq Llama 3.3 70B",
                  autonomous: "Pre-push scan, smart commits"
                },
              ].map((step) => (
                <div
                  key={step.title}
                  className="p-3 rounded-xl bg-white/[0.02] border border-white/5"
                >
                  <step.icon className={`w-5 h-5 text-${step.color}-400 mb-2`} />
                  <h4 className="text-sm font-semibold text-white mb-1">{step.title}</h4>
                  <p className="text-xs text-gray-500 mb-2">{step.desc}</p>
                  <p className="text-[10px] text-gray-600 font-mono mb-1">{step.model}</p>
                  <p className="text-[9px] text-amber-400/60 mb-1.5 flex items-center gap-1">
                    <Zap className="w-2.5 h-2.5" /> {step.autonomous}
                  </p>
                  <div className="flex flex-wrap gap-1">
                    {step.tools.map(t => (
                      <span key={t} className={`text-[9px] font-mono px-1.5 py-0.5 rounded bg-${step.color}-500/10 text-${step.color}-400 border border-${step.color}-500/20`}>
                        {t}
                      </span>
                    ))}
                  </div>
                </div>
              ))}
            </div>

            {/* Architecture Diagram */}
            <div className="p-3 rounded-xl bg-black/30 border border-white/5">
              <p className="text-[10px] text-gray-600 font-mono mb-2">MCP Server Architecture — 5 A2A Tools, 3 Autonomous Agents:</p>
              <pre className="text-[10px] text-gray-500 font-mono leading-relaxed">
{`┌─────────────────────────────────────────────────────────────┐
│  MCP Server (index.js) — 5 A2A Tools Registered              │
│  ├── tools/                                                  │
│  │   ├── generateDocsTool.js  → Atlas  → /api/a2a/start      │
│  │   ├── reviewDocsTool.js    → Nova   → /api/a2a/review     │
│  │   ├── reviseDocsTool.js    → Atlas  → /api/a2a/revise     │
│  │   ├── validateRepoTool.js  → Forge  → /api/a2a/validate   │
│  │   └── pushReadmeTool.js    → Forge  → /api/a2a/push       │
│  ├── controllers/                                            │
│  │   ├── docReviewController.js (HTTP bridge to Flask)       │
│  │   └── repoManipulation.js (Octokit — GitHub API)          │
│  └── existing GitHub tools (create-repo, star-repo, etc.)    │
├─────────────────────────────────────────────────────────────┤
│  AutoDoc Backend (Flask — app.py)                            │
│  ├── agent_loop.py      → Atlas  (Gemini 2.5 Flash)         │
│  │   ├── Self-critique before handoff                        │
│  │   └── Autonomous content trimming                         │
│  ├── evaluator_agent.py → Nova   (Groq Llama 3.3 70B)       │
│  │   ├── Phase 1: Conversational review                      │
│  │   └── Phase 2: Structured JSON scoring                    │
│  ├── github_agent.py    → Forge  (Groq Llama 3.3 70B)       │
│  │   ├── Pre-push content scan                               │
│  │   └── Smart commit message generation                     │
│  └── repo_extractor.py  → Git clone + code analysis         │
└─────────────────────────────────────────────────────────────┘`}
              </pre>
            </div>
          </div>
        )}
      </div>

      {/* Animations CSS */}
      <style>{`
        @keyframes fadeIn {
          from { opacity: 0; transform: translateY(8px); }
          to { opacity: 1; transform: translateY(0); }
        }
        .animate-fadeIn {
          animation: fadeIn 0.4s ease-out;
        }
      `}</style>
    </div>
  );
}
