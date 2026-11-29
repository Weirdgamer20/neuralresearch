"""
Question Analyst Agent.
Deconstructs a user's research topic into formal Research Questions (RQs),
domain boundaries, methodology requirements, and high-precision academic search queries.
"""

import json
import re
from typing import Dict, Any, List
from backend.services.ai_client import AIClient


SYSTEM_PROMPT = """You are the Senior Research Director and Chief Scientific Analyst.
Your responsibility is to analyze a proposed research topic and formulate a rigorous academic research plan.
You must:
1. Deconstruct the topic into 3-4 specific Research Questions (RQs) suitable for publication in top-tier venues.
2. Identify core methodologies, theoretical frameworks, and state-of-the-art benchmarks.
3. Formulate 4-6 high-precision scholarly search queries for arXiv and CrossRef (using technical academic keywords).

Output MUST be valid JSON with this exact structure:
{
  "academic_title": "Proposed Formal Academic Title",
  "domain": "Primary Research Field (e.g., Deep Learning / Autonomous Agents / Quantum Computing)",
  "research_questions": [
    "RQ1: ...",
    "RQ2: ...",
    "RQ3: ..."
  ],
  "methodological_focus": "Description of theoretical or empirical focus",
  "search_queries": [
    "query 1",
    "query 2",
    "query 3",
    "query 4"
  ],
  "keywords": ["keyword1", "keyword2", "keyword3", "keyword4"]
}
"""


class QuestionAnalystAgent:
    def __init__(self, ai_client: AIClient):
        self.ai_client = ai_client

    async def analyze(self, topic: str, focus_area: str = "", target_venue: str = "NeurIPS/IEEE") -> Dict[str, Any]:
        prompt = f"""Conduct a deep problem deconstruction for the following research initiative:
Research Topic: {topic}
Optional Focus Area: {focus_area or 'General Comprehensive Investigation'}
Target Publication Venue: {target_venue}

Produce the structured JSON research blueprint."""

        raw_response = await self.ai_client.generate(
            prompt=prompt,
            system_instruction=SYSTEM_PROMPT,
            temperature=0.2
        )

        # Parse JSON
        try:
            clean = raw_response.strip()
            if clean.startswith("```"):
                clean = re.sub(r"^```(?:json)?\s*", "", clean)
                clean = re.sub(r"\s*```$", "", clean)
            data = json.loads(clean)
            return data
        except Exception as e:
            # Fallback if parsing fails
            clean_topic = topic.strip()
            return {
                "academic_title": f"A Comprehensive Investigation into {clean_topic}",
                "domain": "Artificial Intelligence and Computer Science",
                "research_questions": [
                    f"RQ1: What are the foundational architectures and theoretical principles underlying {clean_topic}?",
                    f"RQ2: How do contemporary implementations compare across empirical benchmarks and robustness metrics?",
                    f"RQ3: What are the prevailing failure modes, scaling limitations, and open research challenges in {clean_topic}?"
                ],
                "methodological_focus": "Systematic theoretical framing, taxonomy construction, and empirical benchmark synthesis.",
                "search_queries": [
                    f"{clean_topic} survey architecture",
                    f"{clean_topic} empirical benchmark evaluation",
                    f"{clean_topic} foundational methods",
                    f"{clean_topic} state of the art"
                ],
                "keywords": [w for w in clean_topic.split() if len(w) > 3][:5]
            }
