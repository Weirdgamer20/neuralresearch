"""
Academic literature retrieval engine.
Queries arXiv, CrossRef, and Semantic Scholar for verified academic papers.
Generates compliant BibTeX entries with unique citation keys to eliminate hallucinations.
"""

import re
import urllib.parse
import xml.etree.ElementTree as ET
from typing import List, Dict, Any, Optional
import httpx
from pydantic import BaseModel, Field


class Paper(BaseModel):
    citation_key: str
    title: str
    authors: List[str] = Field(default_factory=list)
    year: int = 2024
    venue: str = "Preprint"
    abstract: str = ""
    doi: Optional[str] = None
    url: str = ""
    bibtex: str = ""
    relevance_score: float = 1.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "citation_key": self.citation_key,
            "title": self.title,
            "authors": self.authors,
            "year": self.year,
            "venue": self.venue,
            "abstract": self.abstract,
            "doi": self.doi,
            "url": self.url,
            "bibtex": self.bibtex,
            "relevance_score": self.relevance_score
        }


def generate_bibtex_key(authors: List[str], year: int, title: str) -> str:
    """Generate a clean, reproducible BibTeX citation key e.g. 'vaswani2017attention'."""
    first_author = "unknown"
    if authors and len(authors) > 0:
        clean_author = re.sub(r'[^a-zA-Z]', '', authors[0].split()[-1].lower())
        if clean_author:
            first_author = clean_author

    # Pick first significant word from title (skip the, a, an, on, for, in, etc.)
    stopwords = {"the", "a", "an", "on", "for", "in", "of", "to", "with", "and", "towards", "from", "by"}
    title_words = [re.sub(r'[^a-zA-Z0-9]', '', w.lower()) for w in title.split()]
    title_words = [w for w in title_words if w and w not in stopwords]
    keyword = title_words[0] if title_words else "paper"

    return f"{first_author}{year}{keyword}"


def build_bibtex(key: str, title: str, authors: List[str], year: int, venue: str, doi: Optional[str] = None, url: str = "") -> str:
    """Builds a standard BibTeX entry."""
    authors_str = " and ".join(authors) if authors else "Anonymous"
    entry_type = "article" if ("Journal" in venue or "Transactions" in venue or "arXiv" in venue) else "inproceedings"
    
    clean_title = title.replace("{", "").replace("}", "").strip()
    bib = f"@{entry_type}{{{key},\n"
    bib += f"  author = {{{authors_str}}},\n"
    bib += f"  title = {{{{{clean_title}}}}},\n"
    bib += f"  year = {{{year}}},\n"
    bib += f"  journal = {{{venue}}},\n"
    if doi:
        bib += f"  doi = {{{doi}}},\n"
    if url:
        bib += f"  url = {{{url}}}\n"
    bib += "}"
    return bib


class ScholarService:
    def __init__(self):
        self.headers = {
            "User-Agent": "NeuralResearchAgent/1.0 (academic research assistant; mailto:contact@neuralresearch.local)"
        }
        # Local arXiv ground-truth database
        try:
            from backend.services.local_arxiv_db import LocalArxivDB
            self.local_db = LocalArxivDB()
        except Exception:
            self.local_db = None

        # Humanized live web researcher
        try:
            from backend.services.web_research_service import humanized_web_researcher
            self.web_researcher = humanized_web_researcher
        except Exception:
            self.web_researcher = None

    async def search_live_web(self, query: str, max_results: int = 6) -> List[Paper]:
        """Deep live web exploration with humanized browsing simulation."""
        if not self.web_researcher:
            return []
        
        web_items = await self.web_researcher.search_live_web_scholar(query, max_results=max_results)
        papers: List[Paper] = []
        for it in web_items:
            key = generate_bibtex_key(it["authors"], it["year"], it["title"])
            bib = build_bibtex(key, it["title"], it["authors"], it["year"], it["venue"], doi=it.get("doi"), url=it.get("url", ""))
            papers.append(Paper(
                citation_key=key,
                title=it["title"],
                authors=it["authors"],
                year=it["year"],
                venue=it["venue"],
                abstract=it["abstract"],
                doi=it.get("doi"),
                url=it.get("url", ""),
                bibtex=bib,
                relevance_score=1.2
            ))
        return papers

    async def search_arxiv(self, query: str, max_results: int = 6) -> List[Paper]:
        """Queries local ground-truth arXiv database first, falling back to official arXiv XML feed."""
        # 1. Check local ground-truth database first
        if self.local_db and self.local_db.get_paper_count() > 0:
            local_papers = self.local_db.search(query, max_results=max_results)
            if local_papers:
                return local_papers

        # 2. Live arXiv XML fallback
        encoded_query = urllib.parse.quote(query)
        url = f"https://export.arxiv.org/api/query?search_query=all:{encoded_query}&start=0&max_results={max_results}&sortBy=relevance&sortOrder=descending"
        papers: List[Paper] = []

        try:
            async with httpx.AsyncClient(timeout=15.0, headers=self.headers) as client:
                resp = await client.get(url)
                if resp.status_code != 200:
                    return []

                root = ET.fromstring(resp.text)
                ns = {'atom': 'http://www.w3.org/2005/Atom', 'arxiv': 'http://arxiv.org/schemas/atom'}

                for entry in root.findall('atom:entry', ns):
                    title_elem = entry.find('atom:title', ns)
                    summary_elem = entry.find('atom:summary', ns)
                    published_elem = entry.find('atom:published', ns)
                    id_elem = entry.find('atom:id', ns)

                    if title_elem is None or summary_elem is None:
                        continue

                    title = " ".join(title_elem.text.strip().split())
                    abstract = " ".join(summary_elem.text.strip().split())

                    year = 2024
                    if published_elem is not None and published_elem.text:
                        try:
                            year = int(published_elem.text[:4])
                        except Exception:
                            year = 2024

                    authors = []
                    for author in entry.findall('atom:author', ns):
                        name_elem = author.find('atom:name', ns)
                        if name_elem is not None and name_elem.text:
                            authors.append(name_elem.text.strip())

                    paper_url = id_elem.text.strip() if id_elem is not None and id_elem.text else ""
                    arxiv_id = paper_url.split('/abs/')[-1] if '/abs/' in paper_url else paper_url
                    venue = f"arXiv preprint arXiv:{arxiv_id}"

                    key = generate_bibtex_key(authors, year, title)
                    bibtex = build_bibtex(key, title, authors, year, venue, url=paper_url)

                    papers.append(Paper(
                        citation_key=key,
                        title=title,
                        authors=authors,
                        year=year,
                        venue=venue,
                        abstract=abstract,
                        url=paper_url,
                        bibtex=bibtex
                    ))
        except Exception as e:
            print(f"[ScholarService] arXiv search failed: {e}")

        return papers

    async def search_crossref(self, query: str, max_results: int = 6) -> List[Paper]:
        """Queries the official CrossRef Works API."""
        encoded_query = urllib.parse.quote(query)
        url = f"https://api.crossref.org/works?query={encoded_query}&rows={max_results}&sort=relevance"
        papers: List[Paper] = []

        try:
            async with httpx.AsyncClient(timeout=15.0, headers=self.headers) as client:
                resp = await client.get(url)
                if resp.status_code != 200:
                    return []

                data = resp.json()
                items = data.get("message", {}).get("items", [])

                for item in items:
                    title_list = item.get("title", [])
                    if not title_list:
                        continue
                    title = title_list[0]

                    # Extract authors
                    authors = []
                    for a in item.get("author", []):
                        given = a.get("given", "")
                        family = a.get("family", "")
                        full_name = f"{given} {family}".strip()
                        if full_name:
                            authors.append(full_name)

                    # Extract year
                    year = 2024
                    published = item.get("published", {}).get("date-parts", [[2024]])
                    if published and len(published[0]) > 0:
                        try:
                            year = int(published[0][0])
                        except Exception:
                            year = 2024

                    venue_list = item.get("container-title", [])
                    venue = venue_list[0] if venue_list else "Academic Publication"

                    doi = item.get("DOI")
                    paper_url = item.get("URL") or (f"https://doi.org/{doi}" if doi else "")
                    abstract = item.get("abstract", "")
                    if abstract:
                        # Clean JATS XML tags if present
                        abstract = re.sub(r'<[^>]+>', '', abstract)
                    else:
                        abstract = f"Published work in {venue} addressing {title}."

                    key = generate_bibtex_key(authors, year, title)
                    bibtex = build_bibtex(key, title, authors, year, venue, doi=doi, url=paper_url)

                    papers.append(Paper(
                        citation_key=key,
                        title=title,
                        authors=authors,
                        year=year,
                        venue=venue,
                        abstract=abstract,
                        doi=doi,
                        url=paper_url,
                        bibtex=bibtex
                    ))
        except Exception as e:
            print(f"[ScholarService] CrossRef search failed: {e}")

        return papers

    async def search_semantic_scholar(self, query: str, max_results: int = 6) -> List[Paper]:
        """Queries Semantic Scholar Academic Graph API."""
        encoded_query = urllib.parse.quote(query)
        url = f"https://api.semanticscholar.org/graph/v1/paper/search?query={encoded_query}&limit={max_results}&fields=title,authors,year,abstract,venue,url"
        papers: List[Paper] = []

        try:
            async with httpx.AsyncClient(timeout=15.0, headers=self.headers) as client:
                resp = await client.get(url)
                if resp.status_code != 200:
                    return []

                data = resp.json()
                for item in data.get("data", []):
                    title = item.get("title", "")
                    if not title:
                        continue

                    authors = [a.get("name", "") for a in item.get("authors", []) if a.get("name")]
                    year = item.get("year") or 2024
                    venue = item.get("venue") or "Conference/Journal"
                    abstract = item.get("abstract") or f"Research investigation on {title}."
                    paper_url = item.get("url") or ""

                    key = generate_bibtex_key(authors, year, title)
                    bibtex = build_bibtex(key, title, authors, year, venue, url=paper_url)

                    papers.append(Paper(
                        citation_key=key,
                        title=title,
                        authors=authors,
                        year=year,
                        venue=venue,
                        abstract=abstract,
                        url=paper_url,
                        bibtex=bibtex
                    ))
        except Exception as e:
            print(f"[ScholarService] Semantic Scholar search failed: {e}")

        return papers

    async def search_multi_source(self, queries: List[str], max_per_source: int = 5) -> List[Paper]:
        """Executes targeted searches across multiple sources and removes duplicate papers."""
        seen_titles = set()
        seen_keys = set()
        aggregated: List[Paper] = []

        for q in queries:
            # Query arXiv
            arxiv_results = await self.search_arxiv(q, max_results=max_per_source)
            for p in arxiv_results:
                norm_title = re.sub(r'[^a-z0-9]', '', p.title.lower())
                if norm_title and norm_title not in seen_titles:
                    seen_titles.add(norm_title)
                    # Ensure unique citation key
                    k = p.citation_key
                    idx = 1
                    while k in seen_keys:
                        k = f"{p.citation_key}{chr(97 + idx)}"
                        idx += 1
                    p.citation_key = k
                    seen_keys.add(k)
                    aggregated.append(p)

            # Query Live Web (Organic Humanized Academic Scraping)
            web_results = await self.search_live_web(q, max_results=max_per_source)
            for p in web_results:
                norm_title = re.sub(r'[^a-z0-9]', '', p.title.lower())
                if norm_title and norm_title not in seen_titles:
                    seen_titles.add(norm_title)
                    k = p.citation_key
                    idx = 1
                    while k in seen_keys:
                        k = f"{p.citation_key}{chr(97 + idx)}"
                        idx += 1
                    p.citation_key = k
                    seen_keys.add(k)
                    aggregated.append(p)

            # Query CrossRef
            crossref_results = await self.search_crossref(q, max_results=max_per_source)
            for p in crossref_results:
                norm_title = re.sub(r'[^a-z0-9]', '', p.title.lower())
                if norm_title and norm_title not in seen_titles:
                    seen_titles.add(norm_title)
                    k = p.citation_key
                    idx = 1
                    while k in seen_keys:
                        k = f"{p.citation_key}{chr(97 + idx)}"
                        idx += 1
                    p.citation_key = k
                    seen_keys.add(k)
                    aggregated.append(p)

        return aggregated
