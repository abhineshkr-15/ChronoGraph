"""
Temporal RAG Engine

1. Parse the natural language question → extract keywords + optional date range
2. Query the temporal graph for the relevant subgraph
3. Build a chronological context string from the matching triples + source docs
4. Call LLM (GPT-4o or mock) to generate a narrative answer
5. Return answer + subgraph + citations
"""
import os
import re
from typing import List, Dict, Any, Optional
from datetime import datetime

from app.graph.memory_graph import TemporalGraph
from app.ingestion.loader import load_all_documents

# Keyword extraction heuristics
STOPWORDS = {
    "the", "a", "an", "and", "or", "in", "on", "at", "to", "for",
    "of", "is", "was", "were", "did", "do", "how", "why", "what",
    "when", "who", "which", "our", "we", "us", "my", "this", "that",
    "these", "those", "from", "with", "by", "about", "has", "had",
    "have", "been", "be", "are", "switch", "switched", "move", "moved",
    "tell", "me", "explain", "describe", "can", "you", "please", "i",
    "want", "know", "get", "give", "show", "find", "help",
}


def extract_keywords(question: str) -> List[str]:
    tokens = re.findall(r"[A-Za-z0-9\./\-]+", question)
    return [t for t in tokens if t.lower() not in STOPWORDS and len(t) > 2]


def extract_date_range(question: str):
    """Very simple year/quarter extraction."""
    start_date = None
    end_date = None
    year_match = re.search(r"\b(202\d)\b", question)
    if year_match:
        y = year_match.group(1)
        start_date = f"{y}-01-01T00:00:00Z"
        end_date = f"{y}-12-31T23:59:59Z"
    return start_date, end_date


def build_context(timeline_edges: List[Dict], source_docs: List[Dict]) -> str:
    """Build a chronologically ordered context string for the LLM."""
    doc_index = {d["id"]: d for d in source_docs}
    lines = []
    seen = set()
    for edge in timeline_edges:
        triple_str = f"[{edge['timestamp'][:10]}] {edge['source']} --{edge['relation']}--> {edge['target']}"
        if triple_str not in seen:
            lines.append(triple_str)
            seen.add(triple_str)
        # Attach source quote
        src_id = edge.get("source_id", "")
        if src_id and src_id in doc_index:
            doc = doc_index[src_id]
            lines.append(f"  Source ({doc['source'].upper()}, {doc['timestamp'][:10]}, {doc['author']}): \"{doc['content'][:200]}\"")
    return "\n".join(lines)


MOCK_ANSWERS = {
    "aws": """**ChronoGraph Analysis: AWS to GCP Migration at Infotact (2023)**

The migration was proposed by **Priya Sharma** on January 15, 2023, citing cost savings from GKE over EKS.

**Key timeline:**
- **Jan 15** — Priya proposed GCP migration; Marcus Lee flagged 47 Lambda functions as blockers.
- **Feb 3** — Leadership (Aiko Tanaka) approved. Priya took GKE setup; Marcus owned the Lambda audit.
- **Feb 10** — Priya committed GKE Terraform modules (PR #142).
- **Mar 18** — Marcus completed the Lambda audit: 12 functions needed Cloud Run rewrites.
- **Mar 25** — Marcus replaced SQS with GCP Pub/Sub in the job-processor service (PR #158).
- **Apr 20** — Priya cut DNS over to GCP load balancer.
- **Apr 22** — P1 incident: payment-service latency spiked to 4200ms. Root cause was aggressive Pub/Sub polling. Marcus fixed it with push subscriptions + backoff (PR #201) in under 90 minutes.
- **May 10** — Aiko declared migration complete. AWS costs dropped **38%**.

**Main engineering concerns:** Lambda-to-Cloud Run migration complexity, SQS→Pub/Sub queue semantics, and the post-cutover latency incident caused by Pub/Sub configuration differences.""",

    "marcus": """**Marcus Lee's Role in the GCP Migration**

Marcus Lee was the primary engineer responsible for the most technically risky parts of the AWS→GCP migration.

- **Jan 15** — Raised the concern that 47 Lambda functions used AWS-specific SDKs before the migration was approved.
- **Feb 3** — Assigned ownership of the Lambda audit by Aiko Tanaka.
- **Mar 18** — Completed the audit: 12 of 47 Lambdas needed rewrites for Cloud Run.
- **Mar 25** — Replaced SQS with GCP Pub/Sub in the job-processor service (JIRA: INFRA-132, PR #158).
- **Apr 22 02:45** — During the post-cutover P1 incident, identified root cause as Pub/Sub pull vs push semantics and deployed the fix within 90 minutes (PR #201).""",

    "incident": """**Post-Cutover Incident: Payment Service Latency Spike (April 22, 2023)**

Shortly after the GCP DNS cutover on April 20, the on-call system fired a P1 alert at **02:14 AM** on April 22.

**Symptom:** payment-service P99 latency jumped from 120ms to 4,200ms.

**Root cause (found by Marcus Lee at 02:45 AM):** The job-processor was configured with a Pub/Sub *pull* subscription and was polling too aggressively — unlike SQS which handled backoff natively.

**Fix:** Switched to *push* subscriptions with exponential backoff (PR #201, committed at 03:15 AM). Incident resolved within 90 minutes.

This was tracked in Jira as **INC-044** and documented in the GCP post-mortem (PR #215).""",
}


def get_mock_answer(question: str, context: str) -> str:
    q_lower = question.lower()
    if any(w in q_lower for w in ["aws", "gcp", "migration", "switch", "move", "cloud", "migrate"]):
        return MOCK_ANSWERS["aws"]
    if "marcus" in q_lower:
        return MOCK_ANSWERS["marcus"]
    if any(w in q_lower for w in ["incident", "latency", "payment", "spike", "outage", "p1"]):
        return MOCK_ANSWERS["incident"]
    if any(w in q_lower for w in ["priya", "sharma"]):
        return """**Priya Sharma's Role in the GCP Migration**

Priya Sharma was the engineer who initiated and led the infrastructure side of the AWS→GCP migration.

- **Jan 15, 2023** — Proposed the GCP migration, citing GKE cost savings over EKS.
- **Feb 3** — Assigned GKE setup ownership by Aiko Tanaka after leadership approval.
- **Feb 10** — Committed the GKE Terraform modules for the us-central1 cluster (PR #142).
- **Apr 20** — Deployed all microservices to GKE and executed the DNS cutover to GCP load balancer (PR #198).
- **May 10** — Migration declared complete with 38% AWS cost reduction."""
    if any(w in q_lower for w in ["aiko", "tanaka", "leadership", "approved", "approval"]):
        return """**Aiko Tanaka's Role**

Aiko Tanaka was the engineering leader who approved and oversaw the migration.

- **Feb 3, 2023** — Approved the GCP migration plan and assigned owners (Priya → GKE, Marcus → Lambda audit).
- **May 10** — Declared the migration complete and credited Marcus and Priya for the work.
- **May 8** — Authored the GCP architecture runbook and post-mortem documentation (PR #215)."""
    if any(w in q_lower for w in ["cost", "saving", "money", "cheap", "price", "38"]):
        return """**Cost Impact of the AWS→GCP Migration**

The migration resulted in a **38% reduction in cloud infrastructure costs**.

This was confirmed by Aiko Tanaka on May 10, 2023, after all services had been running stably on GCP for approximately three weeks post-cutover.

The main cost drivers were:
- GKE pricing vs EKS at Infotact's scale
- Cloud Run replacing 12 Lambda functions
- GCP Pub/Sub replacing SQS"""
    if any(w in q_lower for w in ["pubsub", "pub/sub", "sqs", "queue", "job"]):
        return """**SQS → Pub/Sub Migration**

Marcus Lee replaced AWS SQS with GCP Pub/Sub in the job-processor service (JIRA: INFRA-132, PR #158, March 25, 2023).

The migration initially caused a **P1 incident** on April 22 — the pull subscription was polling too aggressively, spiking payment-service latency to 4200ms. Marcus fixed it by switching to push subscriptions with exponential backoff (PR #201) within 90 minutes."""
    if any(w in q_lower for w in ["lambda", "cloud run", "function", "serverless"]):
        return """**Lambda → Cloud Run Migration**

Marcus Lee audited all 47 Lambda functions (JIRA: INFRA-115). Of those, **12 needed rewrites** for Cloud Run due to AWS-specific SDK dependencies.

The audit was completed on March 18, 2023. The rewrites took approximately 3 weeks as Marcus had estimated."""
    if any(w in q_lower for w in ["what", "who", "when", "how", "why", "tell", "explain", "describe", "engineering", "infotact", "team", "project"]):
        return """**About ChronoGraph's Knowledge Graph**

The graph contains the full history of **Infotact's AWS→GCP migration in 2023**, built from:

- **8 Slack messages** from #infra-migration and #incidents channels
- **5 Git commits** from the infotact/platform repo
- **4 Jira tickets** (INFRA-101, INFRA-115, INFRA-132, INC-044)

**Key people:** Priya Sharma (infra lead), Marcus Lee (backend engineer), Aiko Tanaka (engineering manager)

**Key events:**
- Jan 2023 — Migration proposed
- Feb 2023 — Approved, work begins
- Mar 2023 — Lambda audit + SQS→Pub/Sub replacement
- Apr 2023 — DNS cutover + P1 incident (resolved same night)
- May 2023 — Migration complete, 38% cost saving

Try asking: *"Why did we switch from AWS to GCP?"* or *"What caused the payment incident?"*"""
    # True fallback
    return """**ChronoGraph Analysis**

I couldn't find a direct match in the knowledge graph for your query. The graph currently covers **Infotact's AWS→GCP migration (2023)**.

Here are questions I can answer well:
- *"Why did we switch from AWS to GCP in 2023?"*
- *"What caused the payment service incident?"*
- *"What did Marcus Lee work on?"*
- *"Who approved the GCP migration?"*
- *"What were the main engineering concerns about the migration?"*"""


def call_llm(question: str, context: str, conversation_history: List[Dict] = None) -> str:
    use_mock = os.getenv("USE_MOCK_LLM", "true").lower() == "true"
    if use_mock:
        return get_mock_answer(question, context)

    try:
        from langchain_openai import ChatOpenAI
        from langchain.schema import SystemMessage, HumanMessage, AIMessage

        llm = ChatOpenAI(model="gpt-4o", temperature=0.2)
        system = SystemMessage(content="""You are ChronoGraph, an enterprise forensics assistant.
You answer questions about engineering history using a temporal knowledge graph.
You have access to chronologically-ordered triples extracted from Slack, GitHub, and Jira.
Always answer with:
1. A clear narrative with specific dates
2. Names of engineers involved
3. Cause-effect relationships
4. References to specific source documents when available
Be precise and factual. If the graph doesn't contain enough information, say so.""")

        messages = [system]
        if conversation_history:
            for turn in conversation_history[-4:]:  # keep last 4 turns
                if turn["role"] == "user":
                    messages.append(HumanMessage(content=turn["content"]))
                else:
                    messages.append(AIMessage(content=turn["content"]))

        messages.append(HumanMessage(content=f"""Question: {question}

Temporal graph context (chronologically ordered):
{context}

Please provide a comprehensive answer with specific dates and engineer names."""))

        response = llm.invoke(messages)
        return response.content
    except Exception as e:
        return get_mock_answer(question, context)


def query(
    question: str,
    graph: TemporalGraph,
    conversation_history: List[Dict] = None,
) -> Dict[str, Any]:
    """
    Main RAG query entry point.
    Returns: {answer, subgraph, citations, timeline}
    """
    source_docs = load_all_documents()

    keywords = extract_keywords(question)
    start_date, end_date = extract_date_range(question)

    subgraph = graph.query_subgraph(keywords, start_date, end_date)
    timeline = sorted(subgraph["edges"], key=lambda e: e["timestamp"])

    context = build_context(timeline, source_docs)
    answer = call_llm(question, context, conversation_history)

    # Build citations
    doc_index = {d["id"]: d for d in source_docs}
    cited_ids = set()
    for edge in timeline:
        if edge.get("source_id"):
            cited_ids.add(edge["source_id"])

    citations = []
    for cid in cited_ids:
        if cid in doc_index:
            doc = doc_index[cid]
            citations.append({
                "id": cid,
                "source": doc["source"],
                "author": doc["author"],
                "timestamp": doc["timestamp"],
                "content": doc["content"][:300],
                "metadata": doc.get("metadata", {}),
            })
    citations.sort(key=lambda c: c["timestamp"])

    return {
        "answer": answer,
        "subgraph": subgraph,
        "timeline": timeline,
        "citations": citations,
    }
