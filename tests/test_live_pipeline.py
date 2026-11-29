import sys, os
sys.path.insert(0, os.path.abspath("."))
import asyncio
from backend.services.ai_client import AIClient
from backend.services.scholar_service import ScholarService
from backend.services.latex_compiler import LatexEngine
from backend.agents.orchestrator import ResearchOrchestrator

async def main():
    ai = AIClient()
    scholar = ScholarService()
    latex = LatexEngine()
    orch = ResearchOrchestrator(ai, scholar, latex)

    topic = "Self-Evolving Artificial Intelligence Through Meta-Learning"
    print("Starting pipeline test for topic:", topic)
    last_event = None
    async for event in orch.execute_research(topic=topic, max_papers=6):
        etype = event.get("type")
        if etype in ("stage_start", "abstract_ready", "section_completed", "research_complete"):
            print(f"-> Event: {etype} | Msg: {event.get('message', '')[:75]}")
        if etype == "research_complete":
            last_event = event

    if last_event:
        print("\n=== PIPELINE VERIFICATION SUCCESS ===")
        print("Session ID:", last_event["session_id"])
        print("Title:", last_event["title"])
        print("Abstract:", last_event["abstract"][:120], "...")
        print("Sections count:", len(last_event["sections"]))
        for i, s in enumerate(last_event["sections"], 1):
            print(f"  [{i}] {s['title']} - {len(s['content'])} characters")
        print("LaTeX Source Total Characters:", len(last_event["tex_source"]))
        print("BibTeX Source Total Characters:", len(last_event["bib_source"]))
    else:
        print("ERROR: Pipeline did not complete.")

if __name__ == "__main__":
    asyncio.run(main())
