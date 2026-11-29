"""
Outline Architect Agent.
Constructs a publication-grade academic paper structure with dedicated subsections,
formal mathematical models, and pre-allocated citation assignments.
"""

import json
import re
from typing import List, Dict, Any
from backend.services.scholar_service import Paper
from backend.services.ai_client import AIClient


SYSTEM_PROMPT = """You are a Principal Scientific Architect and Journal Editor.
Design a complete, scholarly, peer-review-ready research paper outline based on the research questions, literature matrix, and available bibliography.

The outline must follow top-tier academic standards (NeurIPS / ICML / IEEE TPAMI / ACM).
Ensure:
1. Every section has an explicit scholarly purpose and detailed subsections.
2. Only cite keys that exist in the provided bibliography list.
3. Include theoretical formulation, equations, and tabular synthesis sections.

Output MUST be valid JSON:
{
  "title": "Rigorous Publication-Ready Title",
  "abstract_guidelines": "Key points for the abstract",
  "keywords": ["keyword1", "keyword2", "keyword3"],
  "sections": [
    {
      "id": "sec1",
      "number": "1",
      "title": "Introduction",
      "purpose": "Establish motivation, formal problem definition, and explicit list of 3-4 distinct contributions.",
      "target_citations": ["key1", "key2"],
      "subsections": [
        {"title": "Background and Motivation", "points": ["p1", "p2"]},
        {"title": "Open Technical Challenges", "points": ["p1", "p2"]},
        {"title": "Summary of Contributions", "points": ["Explicit 3-bullet list of novelty"]}
      ]
    },
    {
      "id": "sec2",
      "number": "2",
      "title": "Related Work and Taxonomic Synthesis",
      "purpose": "Critically organize literature into distinct architectural paradigms, comparing trade-offs.",
      "target_citations": ["key1", "key2", "key3"],
      "subsections": [...]
    },
    {
      "id": "sec3",
      "number": "3",
      "title": "Methodological Framework and Theoretical Formulations",
      "purpose": "Formalize mathematical models, state loss functions, algorithm pseudocode, and structural proofs.",
      "target_citations": ["key2", "key4"],
      "subsections": [...]
    },
    {
      "id": "sec4",
      "number": "4",
      "title": "Comparative Evaluation and Empirical Analysis",
      "purpose": "Synthesize empirical benchmarks, quantitative performance tables, and comparative trade-off analyses.",
      "target_citations": ["key3", "key5"],
      "subsections": [...]
    },
    {
      "id": "sec5",
      "number": "5",
      "title": "Discussion, Limitations, and Failure Modes",
      "purpose": "Honest critical examination of assumptions, computational boundaries, and societal/robustness impacts.",
      "target_citations": ["key1"],
      "subsections": [...]
    },
    {
      "id": "sec6",
      "number": "6",
      "title": "Conclusion and Future Horizons",
      "purpose": "Synthesize core findings and formulate forward-looking technical research vectors.",
      "target_citations": [],
      "subsections": [...]
    }
  ]
}
"""


class OutlineArchitectAgent:
    def __init__(self, ai_client: AIClient):
        self.ai_client = ai_client

    async def design_outline(
        self,
        topic: str,
        research_blueprint: Dict[str, Any],
        deep_reading: Dict[str, Any],
        papers: List[Paper]
    ) -> Dict[str, Any]:
        valid_keys = [p.citation_key for p in papers]
        keys_summary = ", ".join(valid_keys)

        prompt = f"""Construct the comprehensive academic paper outline for:
Topic: {topic}
Title Candidate: {research_blueprint.get('academic_title')}
Research Questions: {research_blueprint.get('research_questions')}
Identified Gap: {deep_reading.get('identified_research_gap')}

VALID BIBLIOGRAPHY KEYS TO ALLOCATE:
{keys_summary}

Produce the full JSON outline."""

        raw_response = await self.ai_client.generate(
            prompt=prompt,
            system_instruction=SYSTEM_PROMPT,
            temperature=0.25
        )

        try:
            clean = raw_response.strip()
            if clean.startswith("```"):
                clean = re.sub(r"^```(?:json)?\s*", "", clean)
                clean = re.sub(r"\s*```$", "", clean)
            parsed = json.loads(clean)
            if isinstance(parsed, dict) and parsed.get("sections") and len(parsed["sections"]) > 0:
                return parsed
        except Exception:
            pass

        # Deterministic publication-grade outline fallback
            clean_title = research_blueprint.get('academic_title', f"Advancements and Empirical Frameworks in {topic}")
            return {
                "title": clean_title,
                "abstract_guidelines": "Comprehensive synthesis of foundational concepts, comparative benchmarks, and open theoretical limitations.",
                "keywords": research_blueprint.get('keywords', ["Machine Learning", "Empirical Evaluation"]),
                "sections": [
                    {
                        "id": "sec1",
                        "number": "1",
                        "title": "Introduction",
                        "purpose": "Establish motivation, problem definition, and explicit contributions.",
                        "target_citations": valid_keys[:3],
                        "subsections": [{"title": "Motivation and Scope", "points": ["Foundations"]}, {"title": "Key Contributions", "points": ["Contributions"]}]
                    },
                    {
                        "id": "sec2",
                        "number": "2",
                        "title": "Related Work and Taxonomic Synthesis",
                        "purpose": "Categorize prior art and compare methodological paradigms.",
                        "target_citations": valid_keys,
                        "subsections": [{"title": "Architectural Paradigms", "points": ["Taxonomy"]}]
                    },
                    {
                        "id": "sec3",
                        "number": "3",
                        "title": "Methodological and Theoretical Formulation",
                        "purpose": "Formalize mathematical models and conceptual framework.",
                        "target_citations": valid_keys[:4],
                        "subsections": [{"title": "Mathematical Preliminaries", "points": ["Definitions"]}]
                    },
                    {
                        "id": "sec4",
                        "number": "4",
                        "title": "Empirical Synthesis and Comparative Analysis",
                        "purpose": "Provide quantitative performance benchmarks and comparative discussion.",
                        "target_citations": valid_keys[2:6],
                        "subsections": [{"title": "Benchmark Synthesis", "points": ["Evaluation"]}]
                    },
                    {
                        "id": "sec5",
                        "number": "5",
                        "title": "Discussion and Limitations",
                        "purpose": "Critically analyze boundary conditions and scalability limits.",
                        "target_citations": valid_keys[:2],
                        "subsections": [{"title": "Limitations and Failure Modes", "points": ["Constraints"]}]
                    },
                    {
                        "id": "sec6",
                        "number": "6",
                        "title": "Conclusion",
                        "purpose": "Summarize conclusions and delineate future trajectories.",
                        "target_citations": [],
                        "subsections": [{"title": "Concluding Remarks", "points": ["Summary"]}]
                    }
                ]
            }
