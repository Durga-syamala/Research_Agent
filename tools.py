"""Tool definitions and implementations for the research agent."""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
DOCS_DIR = ROOT / "docs"

TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "search_documents",
            "description": "Search local .md and .txt research notes for relevant passages.",
            "parameters": {
                "type": "object",
                "properties": {"query": {"type": "string", "description": "Keywords or question to search for"}},
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": "Search the public web for current information and return titles, snippets, and URLs.",
            "parameters": {
                "type": "object",
                "properties": {"query": {"type": "string", "description": "Search query"}},
                "required": ["query"],
            },
        },
    },
]

def search_documents(query: str, limit: int = 5) -> dict[str, Any]:
    terms = {w.lower() for w in query.split() if len(w) > 2}
    matches = []
    if not DOCS_DIR.exists():
        return {"query": query, "results": [], "message": "docs/ folder does not exist."}

    for path in DOCS_DIR.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in {".md", ".txt"}:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        for paragraph in paragraphs:
            words = {w.lower().strip(".,:;!?()[]{}'\"") for w in paragraph.split()}
            score = len(terms & words)
            if score:
                matches.append({
                    "file": str(path.relative_to(ROOT)),
                    "score": score,
                    "text": paragraph[:1800],
                })
    matches.sort(key=lambda item: item["score"], reverse=True)
    return {"query": query, "results": matches[:limit], "note": "Keyword retrieval; not semantic search."}

def web_search(query: str, max_results: int = 5) -> dict[str, Any]:
    try:
        from ddgs import DDGS
    except ImportError:
        return {"error": "Missing ddgs package. Run: pip install -r requirements.txt"}
    try:
        results = DDGS().text(query, max_results=max_results)
        cleaned = []
        for item in results:
            cleaned.append({
                "title": item.get("title", ""),
                "url": item.get("href", ""),
                "snippet": item.get("body", ""),
            })
        return {"query": query, "results": cleaned}
    except Exception as exc:
        return {"query": query, "error": str(exc), "results": []}

def execute_tool(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(arguments, dict):
        return {"error": "Tool arguments must be a JSON object."}
    if name not in {"search_documents", "web_search"}:
        return {"error": f"Tool '{name}' is not allowed."}
    query = arguments.get("query")
    if not isinstance(query, str) or not query.strip() or len(query) > 500:
        return {"error": "query must be a non-empty string of at most 500 characters."}
    if name == "search_documents":
        return search_documents(query.strip())
    return web_search(query.strip())
