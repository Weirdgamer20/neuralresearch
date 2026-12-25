---
name: Autonomous Academic Validation and Research Agent
description: Multi-agent autonomous academic deep research and IEEE/NeurIPS LaTeX paper generator with verified arXiv, CrossRef, and Semantic Scholar citations, MCP server, and OpenAPI support.
version: 1.1.0
author: Ashish Lal
license: MIT
tags:
  - research
  - academic-writing
  - latex
  - arxiv
  - mcp
  - multi-agent
---

# NeuralResearch

NeuralResearch is an autonomous multi-agent academic deep research workstation that retrieves verified scholarly literature (local arXiv FTS5 index + live arXiv, CrossRef, and Semantic Scholar) and compiles camera-ready IEEE/NeurIPS LaTeX and BibTeX manuscripts.

## Capabilities

1. **Question Formulation & Query Expansion** (`backend/agents/question_analyst.py`): Deconstructs a topic into formal Research Questions (RQs) and targeted search queries.
2. **Multi-Source Literature Retrieval** (`backend/agents/literature_retriever.py`, `backend/services/scholar_service.py`): Queries local arXiv FTS5, live arXiv XML, CrossRef, and Semantic Scholar with verified BibTeX keys.
3. **Deep Reading & Literature Matrix** (`backend/agents/deep_reader.py`): Synthesizes methodologies, benchmarks, and research gaps.
4. **Outline Architecture** (`backend/agents/outline_architect.py`): Plans publication-grade sections and citation allocations.
5. **Section-by-Section LaTeX Authoring** (`backend/agents/academic_writer.py`): Drafts formal academic prose, equations, algorithms, and `booktabs` tables.
6. **Peer Review & LaTeX Bundling** (`backend/agents/peer_reviewer.py`, `backend/services/latex_compiler.py`): Audits citation integrity and exports Overleaf-ready `.zip` bundles.

## Quick Usage

- **MCP Server (`.mcp.json`):** Run `python mcp_server.py` to expose `search_literature` and `generate_research_paper` over JSON-RPC 2.0 stdio.
- **Web Workstation & REST/OpenAPI:** Run `python run.py --host 127.0.0.1 --port 8000` (endpoints: `/health`, `/api/status`, `/api/research/start`, `/api/research/stream/{session_id}`, `/api/research/download/{session_id}/{file_type}`).
- **CLI Mode:** Run `python run.py --cli --topic "Your Research Topic" --venue "NeurIPS/IEEE"`.

## Supported AI Providers

Configure any provider in `.env` (see `.env.example`), or run with no API key using the built-in Academic Synthesis Engine:
- `ANTHROPIC_API_KEY` (Claude)
- `OPENAI_API_KEY` / `OPENAI_BASE_URL` (ChatGPT, Codex, OpenRouter, Ollama)
- `XAI_API_KEY` (Grok)
- `GEMINI_API_KEY` (Google Gemini)
