"use client";

import { useMemo } from "react";
import { format, parseISO } from "date-fns";
import type { Citation } from "@/app/page";

interface TimelineEdge {
  source: string; target: string;
  relation: string; timestamp: string; source_id: string;
}

const SOURCE_COLORS: Record<string, string> = {
  slack:  "#dcfce7",
  github: "#fef3c7",
  jira:   "#ede9fe",
};
const SOURCE_TEXT: Record<string, string> = {
  slack:  "#166534",
  github: "#92400e",
  jira:   "#5b21b6",
};

export default function TimelineViz({ timeline, citations }: { timeline: TimelineEdge[]; citations: Citation[] }) {
  const citationMap = useMemo(() => {
    const m: Record<string, Citation> = {};
    for (const c of citations) m[c.id] = c;
    return m;
  }, [citations]);

  const grouped = useMemo(() => {
    const months: Record<string, TimelineEdge[]> = {};
    for (const edge of timeline) {
      if (!edge.timestamp) continue;
      const key = edge.timestamp.slice(0, 7);
      if (!months[key]) months[key] = [];
      months[key].push(edge);
    }
    return Object.entries(months).sort(([a], [b]) => a.localeCompare(b));
  }, [timeline]);

  if (!timeline.length) {
    return (
      <div style={{ display: "flex", alignItems: "center", justifyContent: "center", height: "100%", color: "#aaa", fontSize: 13 }}>
        Ask a question to see the timeline
      </div>
    );
  }

  return (
    <div style={{ height: "100%", overflowY: "auto", padding: "20px 24px" }}>
      <div style={{ fontSize: 13, fontWeight: 600, color: "#333", marginBottom: 20 }}>
        Timeline — {timeline.length} events
      </div>

      <div style={{ position: "relative" }}>
        {/* vertical line */}
        <div style={{ position: "absolute", left: 6, top: 0, bottom: 0, width: 1, background: "#e5e5e5" }} />

        <div style={{ display: "flex", flexDirection: "column", gap: 20 }}>
          {grouped.map(([month, edges]) => (
            <div key={month}>
              {/* Month header */}
              <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 10 }}>
                <div style={{ width: 13, height: 13, borderRadius: "50%", background: "#2563eb", flexShrink: 0, zIndex: 1 }} />
                <div style={{ fontSize: 12, fontWeight: 600, color: "#2563eb", textTransform: "uppercase", letterSpacing: "0.05em" }}>
                  {format(parseISO(`${month}-01`), "MMMM yyyy")}
                </div>
              </div>

              <div style={{ marginLeft: 26, display: "flex", flexDirection: "column", gap: 8 }}>
                {edges.map((edge, i) => {
                  const citation = citationMap[edge.source_id];
                  const src = citation?.source ?? "github";
                  return (
                    <div key={i} style={{
                      background: "#fff", border: "1px solid #e8e8e8",
                      borderRadius: 8, padding: "10px 14px",
                    }}>
                      <div style={{ display: "flex", alignItems: "flex-start", gap: 8, marginBottom: citation ? 8 : 0 }}>
                        <span style={{
                          fontSize: 10, fontWeight: 600, padding: "2px 7px", borderRadius: 4,
                          background: SOURCE_COLORS[src], color: SOURCE_TEXT[src], flexShrink: 0,
                        }}>
                          {src.toUpperCase()}
                        </span>
                        <span style={{ fontSize: 12, color: "#333", flex: 1 }}>
                          <span style={{ color: "#2563eb", fontWeight: 500 }}>{edge.source}</span>
                          <span style={{ color: "#aaa", margin: "0 5px" }}>→</span>
                          <span style={{ color: "#666", fontSize: 11 }}>{edge.relation}</span>
                          <span style={{ color: "#aaa", margin: "0 5px" }}>→</span>
                          <span style={{ color: "#7c3aed", fontWeight: 500 }}>{edge.target}</span>
                        </span>
                        <span style={{ fontSize: 11, color: "#aaa", flexShrink: 0 }}>
                          {edge.timestamp ? format(parseISO(edge.timestamp), "MMM d") : ""}
                        </span>
                      </div>
                      {citation && (
                        <div style={{
                          fontSize: 11, color: "#666", lineHeight: 1.5,
                          paddingLeft: 10, borderLeft: "2px solid #e5e5e5",
                        }}>
                          <span style={{ color: "#999" }}>{citation.author}: </span>
                          "{citation.content.slice(0, 160)}{citation.content.length > 160 ? "…" : ""}"
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
