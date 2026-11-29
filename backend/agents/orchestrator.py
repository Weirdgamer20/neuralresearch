"""
Master Research Orchestrator.
Coordinates the autonomous multi-agent deep research pipeline:
1. Question Formulation & Query Expansion
2. Multi-Source Scholarly Literature Retrieval (arXiv, CrossRef)
3. Deep Reading & Literature Matrix Synthesis
4. Publication Outline Architecture
5. High-Rigor Academic Drafting (Section-by-Section LaTeX)
6. Conference Peer Review & Quality Auditing
7. LaTeX Packaging & Overleaf/PDF Bundle Generation
"""

import json
import uuid
from typing import AsyncGenerator, Dict, Any, List, Optional
from pathlib import Path

from backend.services.ai_client import AIClient
from backend.services.scholar_service import ScholarService, Paper
from backend.services.latex_compiler import LatexEngine
from backend.agents.question_analyst import QuestionAnalystAgent
from backend.agents.literature_retriever import LiteratureRetrieverAgent
from backend.agents.deep_reader import DeepReaderAgent
from backend.agents.outline_architect import OutlineArchitectAgent
from backend.agents.academic_writer import AcademicWriterAgent
from backend.agents.peer_reviewer import PeerReviewerAgent


class ResearchOrchestrator:
    def __init__(
        self,
        ai_client: AIClient,
        scholar_service: Optional[ScholarService] = None,
        latex_engine: Optional[LatexEngine] = None
    ):
        self.ai_client = ai_client
        self.scholar_service = scholar_service or ScholarService()
        self.latex_engine = latex_engine or LatexEngine()

        self.question_analyst = QuestionAnalystAgent(self.ai_client)
        self.literature_retriever = LiteratureRetrieverAgent(self.scholar_service, self.ai_client)
        self.deep_reader = DeepReaderAgent(self.ai_client)
        self.outline_architect = OutlineArchitectAgent(self.ai_client)
        self.academic_writer = AcademicWriterAgent(self.ai_client)
        self.peer_reviewer = PeerReviewerAgent(self.ai_client)

    async def execute_research(
        self,
        topic: str,
        focus_area: str = "",
        target_venue: str = "NeurIPS/IEEE",
        author_names: Optional[List[str]] = None,
        max_papers: int = 12
    ) -> AsyncGenerator[Dict[str, Any], None]:
        session_id = f"res_{uuid.uuid4().hex[:10]}"
        authors = author_names or ["Autonomous Research System", "Lead Scientist"]

        yield {
            "type": "session_init",
            "session_id": session_id,
            "topic": topic,
            "message": f"Initialized Deep Research Session: {session_id}"
        }

        # ----------------------------------------------------
        # STAGE 1: Problem Formulation & Query Generation
        # ----------------------------------------------------
        yield {
            "type": "stage_start",
            "stage": 1,
            "name": "Problem Formulation & Question Analysis",
            "message": "Analyzing research topic, formulating research questions (RQs), and expanding search queries..."
        }

        research_blueprint = await self.question_analyst.analyze(
            topic=topic,
            focus_area=focus_area,
            target_venue=target_venue
        )

        yield {
            "type": "stage_data",
            "stage": 1,
            "data": research_blueprint,
            "message": f"Formulated {len(research_blueprint.get('research_questions', []))} formal Research Questions."
        }

        # ----------------------------------------------------
        # STAGE 2: Multi-Source Literature Retrieval
        # ----------------------------------------------------
        yield {
            "type": "stage_start",
            "stage": 2,
            "name": "Scholarly Literature Retrieval",
            "message": "Querying arXiv and CrossRef for peer-reviewed literature with verified metadata..."
        }

        queries = research_blueprint.get("search_queries", [topic])
        papers = await self.literature_retriever.retrieve(
            queries=queries,
            research_questions=research_blueprint.get("research_questions", []),
            max_total_papers=max_papers
        )

        yield {
            "type": "stage_data",
            "stage": 2,
            "data": {
                "paper_count": len(papers),
                "papers": [p.to_dict() for p in papers]
            },
            "message": f"Retrieved and verified {len(papers)} academic papers with authentic BibTeX keys."
        }

        # ----------------------------------------------------
        # STAGE 3: Deep Reading & Literature Matrix Synthesis
        # ----------------------------------------------------
        yield {
            "type": "stage_start",
            "stage": 3,
            "name": "Deep Reading & Synthesis",
            "message": "Analyzing papers, building taxonomy, identifying scientific debates, and isolating research gaps..."
        }

        deep_reading = await self.deep_reader.analyze_corpus(topic=topic, papers=papers)

        yield {
            "type": "stage_data",
            "stage": 3,
            "data": deep_reading,
            "message": f"Constructed Literature Matrix across {len(deep_reading.get('literature_matrix', []))} works."
        }

        # ----------------------------------------------------
        # STAGE 4: Outline Architecture
        # ----------------------------------------------------
        yield {
            "type": "stage_start",
            "stage": 4,
            "name": "Outline Architecture",
            "message": "Designing publication-grade paper structure with citation allocation..."
        }

        outline = await self.outline_architect.design_outline(
            topic=topic,
            research_blueprint=research_blueprint,
            deep_reading=deep_reading,
            papers=papers
        )

        paper_title = outline.get("title", research_blueprint.get("academic_title", topic))
        keywords = outline.get("keywords", research_blueprint.get("keywords", []))

        yield {
            "type": "stage_data",
            "stage": 4,
            "data": outline,
            "message": f"Architected structure with {len(outline.get('sections', []))} detailed sections."
        }

        # ----------------------------------------------------
        # STAGE 5: Academic Drafting (Section-by-Section)
        # ----------------------------------------------------
        yield {
            "type": "stage_start",
            "stage": 5,
            "name": "Section-by-Section Drafting",
            "message": "Drafting scholarly abstract and rigorous LaTeX sections..."
        }

        # Draft Abstract
        abstract = await self.academic_writer.draft_abstract(
            title=paper_title,
            topic=topic,
            research_blueprint=research_blueprint,
            deep_reading=deep_reading,
            outline=outline,
            papers=papers
        )

        yield {
            "type": "abstract_ready",
            "abstract": abstract,
            "message": "Academic abstract drafted."
        }

        # Draft each section
        sections = outline.get("sections", [])
        drafted_sections = []
        previous_summary = f"Abstract: {abstract[:200]}..."

        for idx, sec in enumerate(sections, 1):
            yield {
                "type": "section_start",
                "section_index": idx,
                "total_sections": len(sections),
                "section_title": sec.get("title"),
                "message": f"Drafting Section {idx}/{len(sections)}: {sec.get('title')}..."
            }

            sec_content = await self.academic_writer.draft_section(
                paper_title=paper_title,
                section_info=sec,
                deep_reading=deep_reading,
                all_papers=papers,
                previously_written_summary=previous_summary
            )

            drafted_sections.append({
                "id": sec.get("id", f"sec{idx}"),
                "title": sec.get("title"),
                "level": 1,
                "content": sec_content
            })

            previous_summary += f"\nSection {sec.get('title')}: completed."

            yield {
                "type": "section_completed",
                "section_index": idx,
                "total_sections": len(sections),
                "section_title": sec.get("title"),
                "content_preview": sec_content[:300] + "...",
                "full_content": sec_content,
                "message": f"Completed Section {idx}: {sec.get('title')}."
            }

        # ----------------------------------------------------
        # STAGE 6: Conference Peer Review & Quality Audit
        # ----------------------------------------------------
        yield {
            "type": "stage_start",
            "stage": 6,
            "name": "Conference Peer Review",
            "message": "Conducting blind peer review and checking citation validity..."
        }

        peer_review = await self.peer_reviewer.review_manuscript(
            title=paper_title,
            abstract=abstract,
            sections=drafted_sections,
            papers=papers
        )

        yield {
            "type": "stage_data",
            "stage": 6,
            "data": peer_review,
            "message": f"Peer review complete. Recommendation: {peer_review.get('recommendation', 'Accept')}."
        }

        # ----------------------------------------------------
        # STAGE 7: LaTeX Packaging & Assembly
        # ----------------------------------------------------
        yield {
            "type": "stage_start",
            "stage": 7,
            "name": "LaTeX Assembly & Export",
            "message": "Validating LaTeX syntax, compiling BibTeX, and building downloadable bundle..."
        }

        compilation_result = self.latex_engine.assemble_paper(
            session_id=session_id,
            title=paper_title,
            authors=authors,
            abstract=abstract,
            keywords=keywords,
            sections=drafted_sections,
            papers=papers
        )

        # Save session metadata
        session_dir = Path("outputs") / session_id
        meta_file = session_dir / "metadata.json"
        with open(meta_file, "w", encoding="utf-8") as f:
            json.dump({
                "session_id": session_id,
                "topic": topic,
                "title": paper_title,
                "authors": authors,
                "keywords": keywords,
                "abstract": abstract,
                "peer_review": peer_review,
                "compilation": {
                    "cited_count": compilation_result.get("cited_count"),
                    "verified_citations": compilation_result.get("verified_citations"),
                    "missing_citations": compilation_result.get("missing_citations")
                }
            }, f, indent=2)

        yield {
            "type": "research_complete",
            "session_id": session_id,
            "title": paper_title,
            "abstract": abstract,
            "keywords": keywords,
            "sections": drafted_sections,
            "tex_source": compilation_result.get("tex_source"),
            "bib_source": compilation_result.get("bib_source"),
            "zip_path": compilation_result.get("zip_path"),
            "cited_count": compilation_result.get("cited_count"),
            "verified_citations": compilation_result.get("verified_citations"),
            "peer_review": peer_review,
            "message": "Deep Research Paper generation complete! LaTeX and BibTeX bundle ready."
        }
