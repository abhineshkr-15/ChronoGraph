"use client";

import { format, parseISO } from "date-fns";
import type { Citation } from "@/app/page";

const SOURCE_STYLE: Record<string, { bg: string; text: string; label: string }> = {
  slack:  { bg: "#dcfce7", text: "#166534", label: "Slack" },
  github: { bg: "#fef3c7", text: "#92400e", label: "GitHub" },
  jira:   { bg: "#ede9fe", text: "#5b21b6", label: "Jira" },
};

export default function CitationPanel({ citations }: { citations: Citation[] }) {
  if (!citations.length) {
    return (
      <div style={{ display: "flex", alignItems: "center", justifyContent: "center", height: "100%", color: "#aaa", fontSize: 13 }}>
        Citations will appear here after a query
      </div>
    );
  }

  const sections = [
    { label: "Slack Messages", items: citations.filter((c) => c.source === "slack") },
    { label: "Git Commits",    items: citations.filter((c) => c.source === "github") },
    { label: "Jira Tickets",   items: citations.filter((c) => c.source === "jira") },
  ].filter((s) => s.items.length > 0);

  return (
    <div style={{ height: "100%", overflowY: "auto", padding: "20px 24px" }}>
      <div style={{ fontSize: 13, fontWeight: 600, color: "#333", marginBottom: 18 }}>
        {citations.length} source{citations.length !== 1 ? "s" : ""} cited
      </div>

      {sections.map((section) => (
        <div key={section.label} style={{ marginBottom: 24 }}>
          <div style={{ fontSize: 11, fontWeight: 600, color: "#999", textTransform: "uppercase", letterSpacing: "0.05em", marginBottom: 10 }}>
            {section.label}
          </div>
          <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
            {section.items.map((c) => {
              const style = SOURCE_STYLE[c.source] ?? SOURCE_STYLE.github;
              return (
                <div key={c.id} style={{ background: "#fff", border: "1px solid #e8e8e8", borderRadius: 8, padding: "12px 14px" }}>
                  <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 8 }}>
                    <span style={{ fontSize: 10, fontWeight: 600, padding: "2px 7px", borderRadius: 4, background: style.bg, color: style.text }}>
                      {style.label}
                    </span>
                    <span style={{ fontSize: 12, color: "#555" }}>{c.author}</span>
                    <span style={{ fontSize: 11, color: "#aaa", marginLeft: "auto" }}>
                      {c.timestamp ? format(parseISO(c.timestamp), "MMM d, yyyy") : ""}
                    </span>
                  </div>

                  <p style={{ fontSize: 13, color: "#333", lineHeight: 1.55, margin: 0 }}>
                    "{c.content}"
                  </p>

                  <div style={{ marginTop: 8, display: "flex", flexWrap: "wrap", gap: 5 }}>
                    {c.source === "slack"  && c.metadata.channel != null    && <Tag label={c.metadata.channel as string} />}
                    {c.source === "github" && c.metadata.pr_number != null  && <Tag label={`PR #${c.metadata.pr_number}`} />}
                    {c.source === "github" && c.metadata.repo != null       && <Tag label={c.metadata.repo as string} />}
                    {c.source === "jira"   && c.metadata.key != null        && <Tag label={c.metadata.key as string} />}
                    {c.source === "jira"   && Array.isArray(c.metadata.labels) &&
                      (c.metadata.labels as string[]).slice(0, 3).map((l) => <Tag key={l} label={l} />)}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      ))}
    </div>
  );
}

function Tag({ label }: { label: string }) {
  return (
    <span style={{ fontSize: 10, background: "#f5f5f5", border: "1px solid #e5e5e5", borderRadius: 4, padding: "2px 7px", color: "#666" }}>
      {label}
    </span>
  );
}
