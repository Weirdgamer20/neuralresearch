"""
Local arXiv Database with SQLite FTS5 Full-Text Search.
Enables sub-millisecond local literature queries across the Kaggle arXiv metadata dataset.
"""

import os
import re
import sqlite3
from typing import List, Dict, Any, Optional
from pathlib import Path
from backend.services.scholar_service import Paper, generate_bibtex_key, build_bibtex

DB_PATH = Path("data") / "arxiv_local.db"


class LocalArxivDB:
    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or DB_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        # Create standard table and FTS5 virtual table
        cur.execute("""
            CREATE TABLE IF NOT EXISTS papers (
                id TEXT PRIMARY KEY,
                title TEXT,
                authors TEXT,
                categories TEXT,
                abstract TEXT,
                year INTEGER,
                doi TEXT,
                journal_ref TEXT
            )
        """)
        cur.execute("""
            CREATE VIRTUAL TABLE IF NOT EXISTS papers_fts USING fts5(
                id UNINDEXED,
                title,
                abstract,
                authors,
                categories,
                tokenize = 'porter unicode61'
            )
        """)
        conn.commit()
        conn.close()

    def get_paper_count(self) -> int:
        try:
            conn = sqlite3.connect(self.db_path)
            cur = conn.cursor()
            cur.execute("SELECT count(*) FROM papers")
            count = cur.fetchone()[0]
            conn.close()
            return count
        except Exception:
            return 0

    def search(self, query: str, max_results: int = 10, category_prefix: Optional[str] = "cs.") -> List[Paper]:
        """Performs BM25 ranked full-text search against local arXiv database."""
        if self.get_paper_count() == 0:
            return []

        # Clean query for FTS5 (escape special characters)
        clean_terms = re.findall(r'[a-zA-Z0-9]+', query)
        if not clean_terms:
            return []

        fts_query = " OR ".join(clean_terms[:6])

        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()

        try:
            if category_prefix:
                sql = """
                    SELECT p.id, p.title, p.authors, p.categories, p.abstract, p.year, p.doi, p.journal_ref,
                           rank
                    FROM papers_fts f
                    JOIN papers p ON f.id = p.id
                    WHERE papers_fts MATCH ? AND p.categories LIKE ?
                    ORDER BY rank
                    LIMIT ?
                """
                cur.execute(sql, (fts_query, f"%{category_prefix}%", max_results))
            else:
                sql = """
                    SELECT p.id, p.title, p.authors, p.categories, p.abstract, p.year, p.doi, p.journal_ref,
                           rank
                    FROM papers_fts f
                    JOIN papers p ON f.id = p.id
                    WHERE papers_fts MATCH ?
                    ORDER BY rank
                    LIMIT ?
                """
                cur.execute(sql, (fts_query, max_results))

            rows = cur.fetchall()
            papers: List[Paper] = []

            for r in rows:
                pid, title, authors_str, cats, abstract, year, doi, journal_ref, rank = r
                authors = [a.strip() for a in authors_str.split(",") if a.strip()]
                clean_title = " ".join(title.strip().split())
                clean_abstract = " ".join(abstract.strip().split())
                venue = journal_ref or f"arXiv preprint arXiv:{pid} [{cats}]"
                paper_url = f"https://arxiv.org/abs/{pid}"

                key = generate_bibtex_key(authors, year, clean_title)
                bibtex = build_bibtex(key, clean_title, authors, year, venue, doi=doi, url=paper_url)

                papers.append(Paper(
                    citation_key=key,
                    title=clean_title,
                    authors=authors,
                    year=year,
                    venue=venue,
                    abstract=clean_abstract,
                    doi=doi,
                    url=paper_url,
                    bibtex=bibtex,
                    relevance_score=abs(float(rank)) if rank else 1.0
                ))

            conn.close()
            return papers
        except Exception as e:
            print(f"[LocalArxivDB] Search query error: {e}")
            conn.close()
            return []
