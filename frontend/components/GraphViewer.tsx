"use client";

import { useEffect, useState } from "react";
import ReactFlow, {
  Node, Edge, Background, Controls,
  useNodesState, useEdgesState,
  BackgroundVariant, MarkerType,
} from "reactflow";
import "reactflow/dist/style.css";
import type { SubGraph } from "@/app/page";

const NODE_COLORS: Record<string, string> = {
  Person:      "#dbeafe",  // light blue
  Technology:  "#fef9c3",  // light yellow
  Event:       "#fee2e2",  // light red
  JiraTicket:  "#ede9fe",  // light purple
  Entity:      "#f1f5f9",  // light gray
};

const NODE_BORDER: Record<string, string> = {
  Person:      "#93c5fd",
  Technology:  "#fde047",
  Event:       "#fca5a5",
  JiraTicket:  "#c4b5fd",
  Entity:      "#cbd5e1",
};

function layoutNodes(nodes: SubGraph["nodes"]): Node[] {
  const cols = Math.ceil(Math.sqrt(nodes.length));
  return nodes.map((n, i) => ({
    id: n.id,
    position: {
      x: (i % cols) * 200 + (Math.floor(i / cols) % 2 === 0 ? 0 : 100),
      y: Math.floor(i / cols) * 110,
    },
    data: { label: n.label },
    style: {
      background: NODE_COLORS[n.type] ?? "#f1f5f9",
      border: `1px solid ${NODE_BORDER[n.type] ?? "#cbd5e1"}`,
      borderRadius: 8,
      fontSize: 11,
      fontWeight: 500,
      padding: "6px 10px",
      maxWidth: 150,
      color: "#1a1a1a",
    },
  }));
}

function buildEdges(edges: SubGraph["edges"]): Edge[] {
  return edges.map((e, i) => ({
    id: `e-${i}`,
    source: e.source,
    target: e.target,
    label: e.relation,
    labelStyle: { fill: "#666", fontSize: 10 },
    labelBgStyle: { fill: "#fff", fillOpacity: 0.9 },
    markerEnd: { type: MarkerType.ArrowClosed, color: "#999" },
    style: { stroke: "#bbb", strokeWidth: 1.5 },
    type: "smoothstep",
  }));
}

export default function GraphViewer({ subgraph }: { subgraph: SubGraph | null }) {
  const [nodes, setNodes, onNodesChange] = useNodesState([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);
  const [fullGraph, setFullGraph] = useState<SubGraph | null>(null);

  useEffect(() => {
    fetch("/api/graph")
      .then((r) => r.json())
      .then((data: SubGraph) => setFullGraph(data))
      .catch(() => {});
  }, []);

  useEffect(() => {
    const data = subgraph ?? fullGraph;
    if (!data?.nodes.length) return;
    setNodes(layoutNodes(data.nodes));
    setEdges(buildEdges(data.edges));
  }, [subgraph, fullGraph]);

  if (!nodes.length) {
    return (
      <div style={{ display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", height: "100%", color: "#aaa", gap: 8, background: "#fafafa" }}>
        <div style={{ fontSize: 32 }}>⬡</div>
        <div style={{ fontSize: 13 }}>Ask a question to see the knowledge graph</div>
      </div>
    );
  }

  return (
    <div style={{ position: "relative", width: "100%", height: "100%", background: "#fafafa" }}>
      <ReactFlow
        nodes={nodes} edges={edges}
        onNodesChange={onNodesChange} onEdgesChange={onEdgesChange}
        fitView fitViewOptions={{ padding: 0.25 }}
        minZoom={0.2} maxZoom={2}
        proOptions={{ hideAttribution: true }}
      >
        <Background variant={BackgroundVariant.Dots} gap={20} size={1} color="#e5e5e5" />
        <Controls />
      </ReactFlow>

      {/* Legend */}
      <div style={{
        position: "absolute", bottom: 16, left: 16,
        background: "#fff", border: "1px solid #e5e5e5",
        borderRadius: 8, padding: "10px 14px",
        fontSize: 11, color: "#555",
        display: "flex", flexDirection: "column", gap: 5,
      }}>
        {Object.entries(NODE_COLORS).map(([type, bg]) => (
          <div key={type} style={{ display: "flex", alignItems: "center", gap: 7 }}>
            <div style={{ width: 10, height: 10, borderRadius: 3, background: bg, border: `1px solid ${NODE_BORDER[type]}` }} />
            {type}
          </div>
        ))}
      </div>

      {/* Node / edge count */}
      <div style={{
        position: "absolute", top: 12, right: 12,
        background: "#fff", border: "1px solid #e5e5e5",
        borderRadius: 6, padding: "4px 10px",
        fontSize: 11, color: "#888",
      }}>
        {nodes.length} nodes · {edges.length} edges
      </div>
    </div>
  );
}
