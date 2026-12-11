"""
In-memory temporal knowledge graph.
Acts as a drop-in replacement for Neo4j when USE_MOCK_GRAPH=true.

Nodes: entities (people, technologies, events)
Edges: timestamped relations between entities
"""
from typing import List, Dict, Any, Optional
from collections import defaultdict
import re


class TemporalGraph:
    def __init__(self):
        self.nodes: Dict[str, Dict] = {}   # node_id → {id, label, type}
        self.edges: List[Dict] = []         # [{source, target, relation, timestamp, source_id}]
        self._adjacency: Dict[str, List] = defaultdict(list)

    def add_node(self, node_id: str, node_type: str = "Entity"):
        if node_id not in self.nodes:
            self.nodes[node_id] = {"id": node_id, "label": node_id, "type": node_type}

    def add_edge(self, source: str, relation: str, target: str, timestamp: str, source_id: str):
        self.add_node(source, _infer_type(source))
        self.add_node(target, _infer_type(target))
        edge = {
            "source": source,
            "target": target,
            "relation": relation,
            "timestamp": timestamp,
            "source_id": source_id,
        }
        self.edges.append(edge)
        self._adjacency[source].append(edge)
        self._adjacency[target].append(edge)

    def load_triples(self, triples: List[Dict[str, Any]]):
        for t in triples:
            self.add_edge(
                t["subject"], t["predicate"], t["object"],
                t.get("timestamp", ""), t.get("source_id", "")
            )

    def query_subgraph(self, keywords: List[str], start_date: str = None, end_date: str = None) -> Dict:
        """Return nodes + edges relevant to keywords, optionally filtered by date range."""
        matched_nodes = set()
        for kw in keywords:
            kw_lower = kw.lower()
            for node_id in self.nodes:
                if kw_lower in node_id.lower():
                    matched_nodes.add(node_id)

        # Expand 1-hop neighbourhood
        relevant_edges = []
        for edge in self.edges:
            involves_match = edge["source"] in matched_nodes or edge["target"] in matched_nodes
            if not involves_match:
                continue
            if start_date and edge["timestamp"] < start_date:
                continue
            if end_date and edge["timestamp"] > end_date:
                continue
            relevant_edges.append(edge)
            matched_nodes.add(edge["source"])
            matched_nodes.add(edge["target"])

        return {
            "nodes": [self.nodes[n] for n in matched_nodes if n in self.nodes],
            "edges": relevant_edges,
        }

    def get_timeline(self, keywords: List[str]) -> List[Dict]:
        """Return edges sorted by timestamp for a timeline view."""
        subgraph = self.query_subgraph(keywords)
        return sorted(subgraph["edges"], key=lambda e: e["timestamp"])

    def get_all_nodes(self) -> List[Dict]:
        return list(self.nodes.values())

    def get_all_edges(self) -> List[Dict]:
        return self.edges


PERSON_NAMES = {"priya sharma", "marcus lee", "aiko tanaka", "on-call"}
TECH_KEYWORDS = {"aws", "gcp", "gke", "eks", "lambda", "cloud run", "sqs", "pub/sub",
                 "terraform", "kubernetes", "dns", "elb"}


def _infer_type(label: str) -> str:
    lower = label.lower()
    if lower in PERSON_NAMES:
        return "Person"
    if any(t in lower for t in TECH_KEYWORDS):
        return "Technology"
    if re.match(r"[A-Z]+-\d+", label):
        return "JiraTicket"
    if "incident" in lower or "migration" in lower:
        return "Event"
    return "Entity"


# Singleton instance
_graph_instance: Optional[TemporalGraph] = None


def get_graph() -> TemporalGraph:
    global _graph_instance
    if _graph_instance is None:
        _graph_instance = TemporalGraph()
    return _graph_instance
