"use client";

import { useState } from "react";
import ChatPanel from "@/components/ChatPanel";
import GraphViewer from "@/components/GraphViewer";
import TimelineViz from "@/components/TimelineViz";
import CitationPanel from "@/components/CitationPanel";

type Tab = "graph" | "timeline" | "citations";

export interface SubGraph {
  nodes: { id: string; label: string; type: string }[];
  edges: { source: string; target: string; relation: string; timestamp: string; source_id: string }[];
}

export interface Citation {
  id: string;
  source: "slack" | "github" | "jira";
  author: string;
  timestamp: string;
  content: string;
  metadata: Record<string, unknown>;
}

export interface QueryResult {
  answer: string;
  subgraph: SubGraph;
  timeline: SubGraph["edges"];
  citations: Citation[];
}

export default function Home() {
  const [activeTab, setActiveTab] = useState<Tab>("graph");
  const [result, setResult] = useState<QueryResult | null>(null);

  const tabs: { id: Tab; label: string }[] = [
    { id: "graph", label: "Graph" },
    { id: "timeline", label: "Timeline" },
    { id: "citations", label: `Citations${result?.citations?.length ? ` (${result.citations.length})` : ""}` },
  ];

  return (
    <div style={{ display: "flex", height: "100vh", overflow: "hidden" }}>

      {/* Left sidebar — chat */}
      <div style={{
        width: 420,
        flexShrink: 0,
        display: "flex",
        flexDirection: "column",
        borderRight: "1px solid #ddd",
        background: "#f8f8f8",
      }}>
        {/* Header — dark */}
        <div style={{ padding: "14px 18px", borderBottom: "1px solid #2d3748", background: "#1a202c" }}>
          <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
            <div style={{
              width: 32, height: 32, borderRadius: 8,
              background: "#2563eb", color: "#fff",
              display: "flex", alignItems: "center", justifyContent: "center",
              fontWeight: 700, fontSize: 12,
            }}>CG</div>
            <div>
              <div style={{ fontWeight: 600, fontSize: 14, color: "#f0f0f0" }}>ChronoGraph</div>
              <div style={{ fontSize: 11, color: "#9aa5b4" }}>Temporal knowledge graph search</div>
            </div>
          </div>
        </div>

        <ChatPanel onResult={setResult} />
      </div>

      {/* Right panel — visualization */}
      <div style={{ flex: 1, display: "flex", flexDirection: "column", overflow: "hidden", background: "#fafafa" }}>

        {/* Tab bar */}
        <div style={{
          display: "flex", alignItems: "center", gap: 4,
          padding: "10px 16px",
          borderBottom: "1px solid #e8e8e8",
          background: "#fff",
        }}>
          {tabs.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              style={{
                padding: "5px 14px",
                borderRadius: 6,
                border: activeTab === tab.id ? "1px solid #2563eb" : "1px solid transparent",
                background: activeTab === tab.id ? "#eff6ff" : "transparent",
                color: activeTab === tab.id ? "#2563eb" : "#555",
                fontSize: 13,
                fontWeight: activeTab === tab.id ? 600 : 400,
                cursor: "pointer",
              }}
            >
              {tab.label}
            </button>
          ))}
          {!result && (
            <span style={{ marginLeft: "auto", fontSize: 12, color: "#aaa" }}>
              Ask a question to see results
            </span>
          )}
        </div>

        {/* Content */}
        <div style={{ flex: 1, overflow: "hidden" }}>
          {activeTab === "graph" && <GraphViewer subgraph={result?.subgraph ?? null} />}
          {activeTab === "timeline" && <TimelineViz timeline={result?.timeline ?? []} citations={result?.citations ?? []} />}
          {activeTab === "citations" && <CitationPanel citations={result?.citations ?? []} />}
        </div>
      </div>
    </div>
  );
}
