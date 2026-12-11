"""
ChronoGraph FastAPI Server
"""
import os
from contextlib import asynccontextmanager
from typing import List, Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.graph.memory_graph import get_graph
from app.extractor.triples import get_triples
from app.ingestion.loader import load_all_documents
from app.rag import engine as rag_engine


# ── Lifespan (startup / shutdown) ─────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Build the graph on startup
    graph = get_graph()
    documents = load_all_documents()
    triples = get_triples(documents)
    graph.load_triples(triples)
    print(f"[ChronoGraph] Graph loaded: {len(graph.nodes)} nodes, {len(graph.edges)} edges")
    yield


app = FastAPI(title="ChronoGraph API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Request / Response models ──────────────────────────────────────────────────
class ChatMessage(BaseModel):
    role: str  # "user" | "assistant"
    content: str


class QueryRequest(BaseModel):
    question: str
    conversation_history: Optional[List[ChatMessage]] = []


class QueryResponse(BaseModel):
    answer: str
    subgraph: dict
    timeline: list
    citations: list


# ── Routes ─────────────────────────────────────────────────────────────────────
@app.get("/health")
def health():
    graph = get_graph()
    return {
        "status": "ok",
        "nodes": len(graph.nodes),
        "edges": len(graph.edges),
        "mock_llm": os.getenv("USE_MOCK_LLM", "true"),
        "mock_graph": os.getenv("USE_MOCK_GRAPH", "true"),
    }


@app.post("/query", response_model=QueryResponse)
def query_graph(req: QueryRequest):
    graph = get_graph()
    history = [{"role": m.role, "content": m.content} for m in req.conversation_history]
    result = rag_engine.query(req.question, graph, history)
    return QueryResponse(**result)


@app.get("/graph")
def get_full_graph():
    """Return the entire graph for visualization."""
    graph = get_graph()
    return {
        "nodes": graph.get_all_nodes(),
        "edges": graph.get_all_edges(),
    }


@app.get("/graph/search")
def search_graph(q: str = ""):
    """Search the graph by keyword."""
    graph = get_graph()
    if not q:
        return {"nodes": [], "edges": []}
    keywords = q.split()
    return graph.query_subgraph(keywords)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
