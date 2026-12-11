"use client";

import { useState, useRef, useEffect } from "react";
import { Loader2 } from "lucide-react";
import type { QueryResult } from "@/app/page";
import { formatAnswer } from "@/lib/formatAnswer";

interface Message {
  role: "user" | "assistant";
  content: string;
  result?: QueryResult;
}

const SUGGESTED = [
  "Why did we switch from AWS to GCP in 2023?",
  "What caused the payment service incident?",
  "What did Marcus Lee work on?",
  "Who approved the GCP migration?",
];

export default function ChatPanel({ onResult }: { onResult: (r: QueryResult) => void }) {
  const [messages, setMessages] = useState<Message[]>([
    {
      role: "assistant",
      content: "Hi! Ask me anything about your engineering history — I'll search the knowledge graph and give you a cited answer.",
    },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  function getSmallTalkReply(q: string): string | null {
    const t = q.trim().toLowerCase().replace(/[^a-z0-9 ]/g, "");
    if (/^(hi|hey|hello|howdy|hiya|sup|yo)(\s|$)/.test(t))
      return "Hey! Ask me anything about your engineering history — like \"Why did we switch from AWS to GCP?\"";
    if (/^(how are you|how r u|how are u)/.test(t))
      return "Good, ready to search the graph. What do you want to know?";
    if (/^(what are you|who are you|what is chronograph)/.test(t))
      return "I'm ChronoGraph — I answer questions about engineering history using a knowledge graph built from Slack messages, Git commits, and Jira tickets.";
    if (/^(thanks|thank you|thx|ty|cheers)/.test(t))
      return "No problem! Anything else you want to look up?";
    if (/^(bye|goodbye|see you|cya)/.test(t))
      return "See you!";
    if (/^(ok|okay|cool|nice|great|awesome|got it|sure)$/.test(t))
      return "What would you like to know?";
    if (/^(help|\?)$/.test(t))
      return "Try: \"Why did we switch from AWS to GCP?\" or \"What caused the payment incident?\"";
    return null;
  }

  async function handleSubmit(question?: string) {
    const q = question ?? input.trim();
    if (!q || loading) return;
    setInput("");

    setMessages((prev) => [...prev, { role: "user", content: q }]);

    const smallTalk = getSmallTalkReply(q);
    if (smallTalk) {
      setMessages((prev) => [...prev, { role: "assistant", content: smallTalk }]);
      return;
    }

    const history = messages.map((m) => ({ role: m.role, content: m.content }));
    setLoading(true);

    try {
      const res = await fetch("/api/query", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: q, conversation_history: history }),
      });
      const data: QueryResult = await res.json();
      setMessages((prev) => [...prev, { role: "assistant", content: data.answer, result: data }]);
      onResult(data);
    } catch {
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: "Could not reach the backend. Make sure the Python server is running on port 8000." },
      ]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div style={{ display: "flex", flexDirection: "column", flex: 1, overflow: "hidden" }}>

      {/* Messages */}
      <div style={{ flex: 1, overflowY: "auto", padding: "16px", display: "flex", flexDirection: "column", gap: 12 }}>
        {messages.map((msg, i) => (
          <div key={i} style={{ display: "flex", justifyContent: msg.role === "user" ? "flex-end" : "flex-start" }}>
            <div style={{
              maxWidth: "85%",
              padding: "10px 14px",
              borderRadius: msg.role === "user" ? "16px 16px 4px 16px" : "16px 16px 16px 4px",
              background: msg.role === "user" ? "#2563eb" : "#f0f0f0",
              color: msg.role === "user" ? "#fff" : "#1a1a1a",
              fontSize: 13,
              lineHeight: 1.55,
            }}>
              {msg.role === "assistant" ? (
                <div className="answer-text" dangerouslySetInnerHTML={{ __html: formatAnswer(msg.content) }} />
              ) : (
                msg.content
              )}
              {msg.result && (
                <div style={{
                  marginTop: 8, paddingTop: 8,
                  borderTop: "1px solid rgba(0,0,0,0.1)",
                  fontSize: 11, color: msg.role === "user" ? "rgba(255,255,255,0.7)" : "#888",
                  display: "flex", gap: 12,
                }}>
                  <span>{msg.result.subgraph.nodes.length} nodes</span>
                  <span>{msg.result.timeline.length} events</span>
                  <span>{msg.result.citations.length} citations</span>
                </div>
              )}
            </div>
          </div>
        ))}

        {loading && (
          <div style={{ display: "flex", justifyContent: "flex-start" }}>
            <div style={{
              padding: "10px 14px", borderRadius: "16px 16px 16px 4px",
              background: "#f0f0f0", color: "#666", fontSize: 13,
              display: "flex", alignItems: "center", gap: 8,
            }}>
              <Loader2 size={13} style={{ animation: "spin 1s linear infinite" }} />
              Searching…
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      {/* Suggested questions — only on first load */}
      {messages.length <= 1 && (
        <div style={{ padding: "0 16px 10px" }}>
          <div style={{ fontSize: 11, color: "#aaa", marginBottom: 6 }}>Try asking:</div>
          <div style={{ display: "flex", flexDirection: "column", gap: 5 }}>
            {SUGGESTED.map((q) => (
              <button
                key={q}
                onClick={() => handleSubmit(q)}
                style={{
                  textAlign: "left", fontSize: 12, color: "#444",
                  background: "#f7f7f7", border: "1px solid #e5e5e5",
                  borderRadius: 6, padding: "7px 10px", cursor: "pointer",
                  overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap",
                }}
              >
                {q}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Input */}
      <div style={{ padding: "10px 16px 14px", borderTop: "1px solid #e0e0e0", background: "#fff" }}>
        <div style={{
          display: "flex", gap: 8, alignItems: "flex-end",
          border: "1px solid #ddd", borderRadius: 10, padding: "8px 10px",
          background: "#fff",
        }}>
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); handleSubmit(); } }}
            placeholder="Ask about your engineering history…"
            rows={2}
            style={{
              flex: 1, border: "none", outline: "none", resize: "none",
              fontSize: 13, color: "#1a1a1a", background: "transparent",
              fontFamily: "inherit",
            }}
          />
          <button
            onClick={() => handleSubmit()}
            disabled={!input.trim() || loading}
            style={{
              padding: "6px 14px", borderRadius: 7, border: "none",
              background: input.trim() && !loading ? "#2563eb" : "#ddd",
              color: input.trim() && !loading ? "#fff" : "#aaa",
              fontSize: 13, fontWeight: 500, cursor: input.trim() && !loading ? "pointer" : "default",
              flexShrink: 0,
            }}
          >
            Send
          </button>
        </div>
      </div>
    </div>
  );
}
