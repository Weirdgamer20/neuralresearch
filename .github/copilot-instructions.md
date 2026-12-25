# GitHub Copilot Instructions for NeuralResearch

- Use Python 3.10+ type hints and `pathlib.Path` for all file operations.
- Keep `backend/app.py` production-hardened: validate `session_id`, restrict CORS via `ALLOWED_ORIGINS`, and sanitize error messages.
- Route all AI completions through `AIClient` in `backend/services/ai_client.py`.
- Maintain MCP tool compatibility in `mcp_server.py` and OpenAPI compatibility in `backend/app.py`.
