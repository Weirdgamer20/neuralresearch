# NeuralResearch — Universal Agent Instructions (`AGENTS.md`)

This repository is compatible with all major AI coding assistants and agent platforms, including Claude, Claude Code, ChatGPT, Codex, Cursor, Windsurf, Grok, Gemini, Antigravity, Muse, and MCP-compatible agents.

## Project Overview
NeuralResearch is a multi-agent autonomous deep research workstation that retrieves verified academic literature (local arXiv FTS5 + live arXiv, CrossRef, Semantic Scholar) and compiles camera-ready IEEE/NeurIPS LaTeX manuscripts.

## Architecture & Entry Points
- `backend/app.py`: FastAPI REST + SSE server (`/health`, `/api/status`, `/api/research/start`, `/api/research/stream/{session_id}`, `/api/research/download/{session_id}/{file_type}`, `/openapi.json`).
- `mcp_server.py`: Standard Model Context Protocol (MCP) stdio server exposing `search_literature` and `generate_research_paper`.
- `run.py`: CLI and Web Workstation launcher (`python run.py` or `python run.py --cli --topic "..."`).
- `backend/services/ai_client.py`: Multi-provider LLM client supporting Anthropic Claude (`ANTHROPIC_API_KEY`), OpenAI/ChatGPT/Codex (`OPENAI_API_KEY`, `OPENAI_BASE_URL`), xAI Grok (`XAI_API_KEY`), Google Gemini (`GEMINI_API_KEY`), and zero-key fallback synthesis.
- `backend/agents/`: `question_analyst.py`, `literature_retriever.py`, `deep_reader.py`, `outline_architect.py`, `academic_writer.py`, `peer_reviewer.py`, `orchestrator.py`.

## Engineering & Security Rules
1. Never hardcode local absolute filesystem paths (e.g., `C:\Users\...`, `D:\...`) or credentials. Always use `Path(__file__).resolve()`, relative paths, or environment variables.
2. Validate all external inputs at API boundaries (e.g., `session_id` must match `^res_[a-f0-9]{10}$`).
3. Never leak stack traces or secrets in API responses or logs.
4. Run `pytest` or `python -m unittest discover tests` after making changes.
