"""
Neo4j graph store (used in production when USE_MOCK_GRAPH=false).
"""
import os
from typing import List, Dict, Any

try:
    from neo4j import GraphDatabase
    NEO4J_AVAILABLE = True
except ImportError:
    NEO4J_AVAILABLE = False


class Neo4jGraph:
    def __init__(self):
        uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
        user = os.getenv("NEO4J_USER", "neo4j")
        password = os.getenv("NEO4J_PASSWORD", "password")
        if not NEO4J_AVAILABLE:
            raise RuntimeError("neo4j package not installed")
        self.driver = GraphDatabase.driver(uri, auth=(user, password))

    def load_triples(self, triples: List[Dict[str, Any]]):
        with self.driver.session() as session:
            for t in triples:
                session.run(
                    """
                    MERGE (s:Entity {name: $subject})
                    MERGE (o:Entity {name: $object})
                    CREATE (s)-[r:RELATION {
                        type: $predicate,
                        timestamp: $timestamp,
                        source_id: $source_id
                    }]->(o)
                    """,
                    subject=t["subject"],
                    object=t["object"],
                    predicate=t["predicate"],
                    timestamp=t.get("timestamp", ""),
                    source_id=t.get("source_id", ""),
                )

    def query_subgraph(self, keywords: List[str], start_date: str = None, end_date: str = None) -> Dict:
        keyword_conditions = " OR ".join([f"n.name CONTAINS '{kw}'" for kw in keywords])
        date_filter = ""
        if start_date:
            date_filter += f" AND r.timestamp >= '{start_date}'"
        if end_date:
            date_filter += f" AND r.timestamp <= '{end_date}'"

        cypher = f"""
        MATCH (n)-[r]->(m)
        WHERE ({keyword_conditions})
        {date_filter}
        RETURN n, r, m
        ORDER BY r.timestamp
        """
        with self.driver.session() as session:
            result = session.run(cypher)
            nodes = {}
            edges = []
            for record in result:
                n = record["n"]
                m = record["m"]
                r = record["r"]
                nodes[n["name"]] = {"id": n["name"], "label": n["name"], "type": "Entity"}
                nodes[m["name"]] = {"id": m["name"], "label": m["name"], "type": "Entity"}
                edges.append({
                    "source": n["name"],
                    "target": m["name"],
                    "relation": r.type,
                    "timestamp": r.get("timestamp", ""),
                    "source_id": r.get("source_id", ""),
                })
            return {"nodes": list(nodes.values()), "edges": edges}

    def close(self):
        self.driver.close()
