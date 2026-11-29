"""
Literature Retriever Agent.
Executes targeted academic queries across scholarly repositories, evaluates relevance,
and curates a verified academic bibliography to eliminate citation hallucination.
"""

from typing import List, Dict, Any
from backend.services.scholar_service import ScholarService, Paper
from backend.services.ai_client import AIClient


class LiteratureRetrieverAgent:
    def __init__(self, scholar_service: ScholarService, ai_client: AIClient):
        self.scholar_service = scholar_service
        self.ai_client = ai_client

    async def retrieve(
        self,
        queries: List[str],
        research_questions: List[str],
        max_total_papers: int = 15
    ) -> List[Paper]:
        """
        Retrieves real papers from scholarly sources, deduplicates, and filters by relevance.
        """
        raw_papers = await self.scholar_service.search_multi_source(queries, max_per_source=4)

        if not raw_papers:
            # Fallback placeholder papers if network was temporarily unreachable
            return []

        # Simple keyword-based relevance weighting against research questions
        rq_terms = set()
        for rq in research_questions:
            for word in rq.lower().split():
                if len(word) > 3:
                    rq_terms.add(word)

        for p in raw_papers:
            text = (p.title + " " + p.abstract).lower()
            matches = sum(1 for term in rq_terms if term in text)
            p.relevance_score = 1.0 + (matches * 0.2)

        # Sort by relevance
        raw_papers.sort(key=lambda x: x.relevance_score, reverse=True)
        curated = raw_papers[:max_total_papers]
        return curated
