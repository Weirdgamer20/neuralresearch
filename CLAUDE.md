# CLAUDE.md

This file provides guidance to Claude and Claude Code when working with this repository.

## Quick Commands
- Start Web Server: `python run.py --host 127.0.0.1 --port 8000`
- Run CLI Research: `python run.py --cli --topic "Your Research Topic" --venue "NeurIPS/IEEE"`
- Start MCP Server: `python mcp_server.py` (configured in `.mcp.json`)
- Run Tests: `python -m unittest discover tests`

## Supported AI Providers
Configure any provider in `.env` (see `.env.example`):
- `ANTHROPIC_API_KEY` (Claude)
- `OPENAI_API_KEY` / `OPENAI_BASE_URL` (ChatGPT / Codex / OpenRouter / Ollama)
- `XAI_API_KEY` (Grok)
- `GEMINI_API_KEY` (Google Gemini)

## Key Conventions
- Keep all paths portable using `pathlib.Path` relative to `BASE_DIR`.
- Preserve LaTeX and BibTeX citation verification in `backend/services/latex_compiler.py`.
- Never commit `.env`, `outputs/`, or `data/*.db`.
