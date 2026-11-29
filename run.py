"""
NeuralResearch Launcher.
Supports both running the FastAPI web server & UI, or running deep research directly via CLI.
"""

import sys
import os
import argparse
import asyncio
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from backend.services.ai_client import AIClient
from backend.services.scholar_service import ScholarService
from backend.services.latex_compiler import LatexEngine
from backend.agents.orchestrator import ResearchOrchestrator


def run_server(host: str = "127.0.0.1", port: int = 8000, reload: bool = False):
    """Starts the FastAPI Web Workstation."""
    import uvicorn
    print("=" * 65)
    print(" 🚀 NeuralResearch Autonomous Academic Workstation")
    print(f" 🌐 Access Web UI at: http://{host}:{port}")
    print("=" * 65)
    uvicorn.run("backend.app:app", host=host, port=port, reload=reload)


async def run_cli_research(topic: str, focus: str, venue: str, max_papers: int):
    """Runs the deep research pipeline from the command line with rich console output."""
    print("=" * 65)
    print(" 🚀 Starting Autonomous Deep Research CLI")
    print(f" 📌 Topic: {topic}")
    print(f" 🎯 Venue: {venue}")
    print("=" * 65)

    ai_client = AIClient()
    if not ai_client.is_configured():
        print("\n❌ Error: GEMINI_API_KEY environment variable is not set.")
        print("Please set GEMINI_API_KEY or use the Web UI to enter your key.")
        print("Get your API key at: https://aistudio.google.com/app/api-keys\n")
        return

    orchestrator = ResearchOrchestrator(ai_client)

    async for event in orchestrator.execute_research(
        topic=topic,
        focus_area=focus,
        target_venue=venue,
        max_papers=max_papers
    ):
        etype = event.get("type")
        msg = event.get("message", "")

        if etype == "stage_start":
            stage_num = event.get("stage")
            stage_name = event.get("name")
            print(f"\n[Stage {stage_num}] ▶ {stage_name}: {msg}")
        elif etype == "stage_data":
            print(f"   ✓ {msg}")
        elif etype == "section_start":
            print(f"   ✍  Drafting: {event.get('section_title')}...")
        elif etype == "section_completed":
            print(f"   ✓ Completed: {event.get('section_title')}")
        elif etype == "research_complete":
            print("\n" + "=" * 65)
            print(" 🎉 RESEARCH PAPER GENERATION COMPLETE!")
            print(f" 📄 Title: {event.get('title')}")
            print(f" 📦 Overleaf Bundle: {event.get('zip_path')}")
            print(f" 📚 Verified Citations: {event.get('verified_citations')}")
            print("=" * 65)


def main():
    parser = argparse.ArgumentParser(description="NeuralResearch Deep Academic Researcher")
    parser.add_argument("--server", action="store_true", default=True, help="Run the web workstation (default: True)")
    parser.add_argument("--host", type=str, default="127.0.0.1", help="Server host")
    parser.add_argument("--port", type=int, default=8000, help="Server port")
    parser.add_argument("--cli", action="store_true", help="Run in headless CLI mode instead of server")
    parser.add_argument("--topic", type=str, help="Research topic for CLI mode")
    parser.add_argument("--focus", type=str, default="", help="Methodology focus")
    parser.add_argument("--venue", type=str, default="NeurIPS/IEEE", help="Target venue style")
    parser.add_argument("--max-papers", type=int, default=12, help="Number of papers to retrieve")

    args = parser.parse_args()

    if args.cli:
        if not args.topic:
            print("Error: --topic is required when running in --cli mode.")
            sys.exit(1)
        asyncio.run(run_cli_research(args.topic, args.focus, args.venue, args.max_papers))
    else:
        run_server(host=args.host, port=args.port)


if __name__ == "__main__":
    main()
