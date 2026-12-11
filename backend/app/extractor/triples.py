"""
Graph Extractor — extracts (Entity)-[RELATION]->(Entity) triples from documents.

In production: uses LlamaIndex + a local LLM (Llama 3) for extraction.
In demo mode (USE_MOCK_LLM=true): returns pre-built triples from mock data
to avoid requiring an LLM API key.
"""
import os
from typing import List, Dict, Any, Tuple

# Triple format: (subject, predicate, object, timestamp, source_doc_id)
Triple = Tuple[str, str, str, str, str]


MOCK_TRIPLES: List[Dict[str, Any]] = [
    # People → Technologies
    {"subject": "Priya Sharma", "predicate": "PROPOSED", "object": "GCP Migration", "timestamp": "2023-01-15T09:23:00Z", "source_id": "slack_001"},
    {"subject": "Priya Sharma", "predicate": "LED", "object": "GKE Setup", "timestamp": "2023-02-03T14:30:00Z", "source_id": "slack_003"},
    {"subject": "Priya Sharma", "predicate": "AUTHORED", "object": "GKE Terraform Modules", "timestamp": "2023-02-10T17:30:00Z", "source_id": "git_001"},
    {"subject": "Priya Sharma", "predicate": "EXECUTED", "object": "DNS Cutover", "timestamp": "2023-04-20T09:45:00Z", "source_id": "slack_005"},

    {"subject": "Marcus Lee", "predicate": "RAISED_CONCERN", "object": "Lambda Audit", "timestamp": "2023-01-15T10:05:00Z", "source_id": "slack_002"},
    {"subject": "Marcus Lee", "predicate": "OWNED", "object": "Lambda Audit", "timestamp": "2023-02-03T14:30:00Z", "source_id": "slack_003"},
    {"subject": "Marcus Lee", "predicate": "REPLACED", "object": "SQS with Pub/Sub", "timestamp": "2023-03-25T12:00:00Z", "source_id": "git_002"},
    {"subject": "Marcus Lee", "predicate": "RESOLVED", "object": "Payment Service Incident", "timestamp": "2023-04-22T02:45:00Z", "source_id": "slack_007"},

    {"subject": "Aiko Tanaka", "predicate": "APPROVED", "object": "GCP Migration Plan", "timestamp": "2023-02-03T14:30:00Z", "source_id": "slack_003"},
    {"subject": "Aiko Tanaka", "predicate": "AUTHORED", "object": "GCP Architecture Runbook", "timestamp": "2023-05-08T11:00:00Z", "source_id": "git_005"},

    # Technologies → Technologies
    {"subject": "AWS", "predicate": "REPLACED_BY", "object": "GCP", "timestamp": "2023-04-22T00:00:00Z", "source_id": "slack_008"},
    {"subject": "SQS", "predicate": "REPLACED_BY", "object": "Pub/Sub", "timestamp": "2023-03-25T12:00:00Z", "source_id": "git_002"},
    {"subject": "Lambda", "predicate": "MIGRATED_TO", "object": "Cloud Run", "timestamp": "2023-03-18T11:00:00Z", "source_id": "slack_004"},
    {"subject": "EKS", "predicate": "REPLACED_BY", "object": "GKE", "timestamp": "2023-02-10T17:30:00Z", "source_id": "git_001"},
    {"subject": "AWS ELB", "predicate": "REPLACED_BY", "object": "GCP Load Balancer", "timestamp": "2023-04-20T20:00:00Z", "source_id": "git_004"},

    # Events
    {"subject": "Pub/Sub Push Config", "predicate": "FIXED", "object": "Payment Service Incident", "timestamp": "2023-04-22T03:15:00Z", "source_id": "git_003"},
    {"subject": "GCP Migration", "predicate": "REDUCED_COST_BY", "object": "38%", "timestamp": "2023-05-10T16:00:00Z", "source_id": "slack_008"},
    {"subject": "GCP Migration", "predicate": "CAUSED", "object": "Payment Service Incident", "timestamp": "2023-04-22T02:14:00Z", "source_id": "slack_006"},

    # Jira tickets
    {"subject": "Priya Sharma", "predicate": "REPORTED_IN", "object": "INFRA-101", "timestamp": "2023-01-10T08:00:00Z", "source_id": "jira_001"},
    {"subject": "Marcus Lee", "predicate": "REPORTED_IN", "object": "INFRA-115", "timestamp": "2023-02-05T09:00:00Z", "source_id": "jira_002"},
    {"subject": "Marcus Lee", "predicate": "REPORTED_IN", "object": "INFRA-132", "timestamp": "2023-03-01T10:00:00Z", "source_id": "jira_003"},
    {"subject": "Marcus Lee", "predicate": "RESOLVED_IN", "object": "INC-044", "timestamp": "2023-04-22T04:00:00Z", "source_id": "jira_004"},
]


def extract_triples_mock() -> List[Dict[str, Any]]:
    """Return pre-built triples (no LLM required)."""
    return MOCK_TRIPLES


def extract_triples_llm(documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Use LlamaIndex KnowledgeGraphIndex to extract triples.
    Requires OPENAI_API_KEY or a local LLM endpoint.
    Falls back to mock if extraction fails.
    """
    try:
        from llama_index.core import Document, KnowledgeGraphIndex, Settings
        from llama_index.llms.openai import OpenAI

        Settings.llm = OpenAI(model="gpt-4o-mini", temperature=0)
        llama_docs = [
            Document(text=d["content"], metadata={"timestamp": d["timestamp"], "source_id": d["id"]})
            for d in documents
        ]
        index = KnowledgeGraphIndex.from_documents(
            llama_docs,
            max_triplets_per_chunk=5,
            include_embeddings=False,
        )
        triples = []
        for rel in index.get_networkx_graph().edges(data=True):
            triples.append({
                "subject": rel[0],
                "predicate": rel[2].get("label", "RELATED_TO"),
                "object": rel[1],
                "timestamp": rel[2].get("timestamp", ""),
                "source_id": rel[2].get("source_id", ""),
            })
        return triples if triples else extract_triples_mock()
    except Exception as e:
        print(f"[extractor] LLM extraction failed ({e}), using mock triples.")
        return extract_triples_mock()


def get_triples(documents: List[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
    use_mock = os.getenv("USE_MOCK_LLM", "true").lower() == "true"
    if use_mock or documents is None:
        return extract_triples_mock()
    return extract_triples_llm(documents)
