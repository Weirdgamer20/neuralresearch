"""
Automated Verification Suite for NeuralResearch Architecture.
Tests scholar parsing, BibTeX generation, LaTeX compilation, and FastAPI endpoint routes.
"""

import sys
import unittest
import tempfile
import os
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.services.scholar_service import generate_bibtex_key, build_bibtex, Paper
from backend.services.latex_compiler import LatexEngine
from backend.services.ai_client import AIClient
from backend.agents.question_analyst import QuestionAnalystAgent


class TestScholarService(unittest.TestCase):
    def test_bibtex_key_generation(self):
        authors = ["Ashish Vaswani", "Noam Shazeer", "Niki Parmar"]
        year = 2017
        title = "Attention Is All You Need"
        key = generate_bibtex_key(authors, year, title)
        self.assertEqual(key, "vaswani2017attention")

    def test_build_bibtex(self):
        authors = ["Geoffrey Hinton", "Oriol Vinyals"]
        key = "hinton2015distilling"
        title = "Distilling the Knowledge in a Neural Network"
        year = 2015
        venue = "arXiv preprint arXiv:1503.02531"
        bib = build_bibtex(key, title, authors, year, venue)

        self.assertIn("@article{hinton2015distilling,", bib)
        self.assertIn("author = {Geoffrey Hinton and Oriol Vinyals}", bib)
        self.assertIn("year = {2015}", bib)


class TestLatexEngine(unittest.TestCase):
    def test_latex_assembly_and_citation_validation(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            engine = LatexEngine(output_dir=tmp_dir)
            session_id = "test_sess_001"
            title = "Empirical Analysis of Deep Agent Systems"
            authors = ["Alice Researcher", "Bob Scientist"]
            abstract = "This paper presents a formal investigation into autonomous research agents."
            keywords = ["Deep Research", "Multi-Agent Systems"]
            
            p1 = Paper(
                citation_key="vaswani2017attention",
                title="Attention Is All You Need",
                authors=["Ashish Vaswani"],
                year=2017,
                venue="NeurIPS",
                abstract="Transformer model.",
                bibtex="@article{vaswani2017attention,\n  author = {Ashish Vaswani},\n  title = {Attention Is All You Need}\n}"
            )
            
            sections = [
                {
                    "title": "Introduction",
                    "content": "As established by \\cite{vaswani2017attention}, sequence transduction models rely heavily on self-attention."
                }
            ]

            result = engine.assemble_paper(
                session_id=session_id,
                title=title,
                authors=authors,
                abstract=abstract,
                keywords=keywords,
                sections=sections,
                papers=[p1]
            )

            # Check that files were created
            self.assertTrue(os.path.exists(result["tex_path"]))
            self.assertTrue(os.path.exists(result["bib_path"]))
            self.assertTrue(os.path.exists(result["zip_path"]))

            # Verify citations
            self.assertEqual(result["cited_count"], 1)
            self.assertEqual(result["verified_citations"], 1)
            self.assertEqual(len(result["missing_citations"]), 0)


class TestAppIntegrity(unittest.TestCase):
    def test_fastapi_app_routes(self):
        from backend.app import app
        route_paths = [route.path for route in app.routes]
        self.assertIn("/api/status", route_paths)
        self.assertIn("/api/settings", route_paths)
        self.assertIn("/api/research/start", route_paths)
        self.assertIn("/api/research/stream/{session_id}", route_paths)
        self.assertIn("/api/research/download/{session_id}/{file_type}", route_paths)


if __name__ == "__main__":
    unittest.main()
