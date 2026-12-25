"""
Universal Model Context Protocol (MCP) Stdio Server for NeuralResearch.
Compatible with Claude Desktop, Claude Code, Cursor, Windsurf, Codex CLI,
Antigravity, and any standard MCP 2024-11-05 / 2025-03-26 JSON-RPC 2.0 client.
"""

import sys
import os
import json
import asyncio
from pathlib import Path
from typing import Any, Dict

# Ensure project root is importable regardless of caller CWD
sys.path.insert(0, str(Path(__file__).resolve().parent))

from backend.services.ai_client import AIClient
from backend.services.scholar_service import ScholarService
from backend.services.latex_compiler import LatexEngine
from backend.agents.orchestrator import ResearchOrchestrator


SERVER_INFO = {
    "name": "neuralresearch",
    "version": "1.1.0",
}

TOOLS = [
    {
        "name": "search_literature",
        "description": "Search peer-reviewed scholarly literature across local arXiv index, live arXiv, CrossRef, and Semantic Scholar with verified BibTeX metadata.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Academic search query"},
                "max_results": {"type": "integer", "default": 5, "minimum": 1, "maximum": 25},
            },
            "required": ["query"],
        },
    },
    {
        "name": "generate_research_paper",
        "description": "Run the 7-stage autonomous multi-agent pipeline to synthesize literature, draft a camera-ready IEEE/NeurIPS LaTeX paper, and verify citations.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "topic": {"type": "string", "description": "Research topic or hypothesis"},
                "focus_area": {"type": "string", "default": "", "description": "Optional methodological focus"},
                "target_venue": {"type": "string", "default": "NeurIPS/IEEE", "description": "Target venue style (NeurIPS/IEEE)"},
                "max_papers": {"type": "integer", "default": 8, "minimum": 3, "maximum": 25},
            },
            "required": ["topic"],
        },
    },
]


async def handle_tool_call(name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
    if name == "search_literature":
        query = str(arguments.get("query", "")).strip()
        if not query:
            return {"isError": True, "content": [{"type": "text", "text": "Parameter 'query' is required."}]}
        max_results = int(arguments.get("max_results", 5))
        scholar = ScholarService()
        papers = await scholar.search_multi_source([query], max_per_source=max_results)
        results = [p.to_dict() for p in papers[:max_results]]
        return {"content": [{"type": "text", "text": json.dumps(results, indent=2)}]}

    if name == "generate_research_paper":
        topic = str(arguments.get("topic", "")).strip()
        if not topic:
            return {"isError": True, "content": [{"type": "text", "text": "Parameter 'topic' is required."}]}
        focus_area = str(arguments.get("focus_area", ""))
        target_venue = str(arguments.get("target_venue", "NeurIPS/IEEE"))
        max_papers = int(arguments.get("max_papers", 8))

        ai_client = AIClient()
        scholar = ScholarService()
        latex = LatexEngine(output_dir=os.getenv("NEURALRESEARCH_OUTPUT_DIR", "outputs"))
        orch = ResearchOrchestrator(ai_client, scholar, latex)

        final_event = None
        async for event in orch.execute_research(
            topic=topic,
            focus_area=focus_area,
            target_venue=target_venue,
            max_papers=max_papers,
        ):
            if event.get("type") == "research_complete":
                final_event = event

        if not final_event:
            return {"isError": True, "content": [{"type": "text", "text": "Research pipeline did not complete."}]}

        summary = {
            "session_id": final_event["session_id"],
            "title": final_event["title"],
            "abstract": final_event["abstract"],
            "sections_count": len(final_event.get("sections", [])),
            "verified_citations": final_event.get("verified_citations"),
            "peer_review": final_event.get("peer_review"),
        }
        return {"content": [{"type": "text", "text": json.dumps(summary, indent=2)}]}

    return {"isError": True, "content": [{"type": "text", "text": f"Unknown tool: {name}"}]}


async def dispatch_request(msg: Dict[str, Any]) -> Dict[str, Any] | None:
    req_id = msg.get("id")
    method = msg.get("method", "")
    params = msg.get("params") or {}

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": SERVER_INFO,
            },
        }
    if method == "notifications/initialized":
        return None
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        result = await handle_tool_call(params.get("name", ""), params.get("arguments") or {})
        return {"jsonrpc": "2.0", "id": req_id, "result": result}

    if req_id is not None:
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32601, "message": f"Method not found: {method}"},
        }
    return None


async def main():
    loop = asyncio.get_running_loop()
    reader = asyncio.StreamReader()
    protocol = asyncio.StreamReaderProtocol(reader)
    await loop.connect_read_pipe(lambda: protocol, sys.stdin)

    while True:
        line = await reader.readline()
        if not line:
            break
        raw = line.decode("utf-8", errors="replace").strip()
        if not raw:
            continue
        try:
            msg = json.loads(raw)
        except json.JSONDecodeError:
            continue
        resp = await dispatch_request(msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    asyncio.run(main())
