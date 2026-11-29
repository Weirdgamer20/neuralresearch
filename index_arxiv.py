"""
Fast Streaming Indexer for Kaggle arXiv Dataset.
Reads arxiv-metadata-oai-snapshot.json and indexes papers into local SQLite FTS5 database.
Uses constant ~50MB RAM and batch commits for maximum indexing throughput.
"""

import os
import sys
import json
import sqlite3
import argparse
import time
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

DEFAULT_JSON_PATH = os.getenv(
    "ARXIV_DATASET_PATH",
    os.path.join(os.path.expanduser("~"), ".cache", "kagglehub", "datasets", "Cornell-University", "arxiv", "versions", "313", "arxiv-metadata-oai-snapshot.json")
)
DB_PATH = Path("data") / "arxiv_local.db"


def index_arxiv_dataset(
    json_path: str = DEFAULT_JSON_PATH,
    category_filter: str = "cs.",  # Default: all Computer Science papers (cs.AI, cs.LG, cs.CL, etc.)
    max_records: int = 150000,
    batch_size: int = 10000
):
    print("=" * 65)
    print(" 🚀 arXiv Local Indexer (SQLite FTS5 Full-Text Engine)")
    print(f" 📂 Source File: {json_path}")
    print(f" 🎯 Category Filter: {category_filter or 'All Categories'}")
    print(f" 📊 Target Max Records: {max_records:,}")
    print(f" 💾 Database: {DB_PATH.resolve()}")
    print("=" * 65)

    if not os.path.exists(json_path):
        print(f"❌ Error: Dataset file not found at {json_path}")
        return

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Create tables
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

    start_time = time.time()
    batch_papers = []
    batch_fts = []
    indexed_count = 0
    scanned_count = 0

    with open(json_path, "r", encoding="utf-8") as f:
        for line in f:
            scanned_count += 1
            try:
                item = json.loads(line)
            except Exception:
                continue

            cats = item.get("categories", "")
            if category_filter and category_filter not in cats:
                continue

            pid = item.get("id", "")
            title = item.get("title", "").strip()
            authors = item.get("authors", "").strip()
            abstract = item.get("abstract", "").strip()
            doi = item.get("doi") or ""
            journal_ref = item.get("journal-ref") or ""

            # Extract year from update_date or version
            year = 2024
            update_date = item.get("update_date", "")
            if update_date and len(update_date) >= 4:
                try:
                    year = int(update_date[:4])
                except Exception:
                    year = 2024

            batch_papers.append((pid, title, authors, cats, abstract, year, doi, journal_ref))
            batch_fts.append((pid, title, abstract, authors, cats))
            indexed_count += 1

            if len(batch_papers) >= batch_size:
                cur.executemany("""
                    INSERT OR REPLACE INTO papers (id, title, authors, categories, abstract, year, doi, journal_ref)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, batch_papers)
                cur.executemany("""
                    INSERT INTO papers_fts (id, title, abstract, authors, categories)
                    VALUES (?, ?, ?, ?, ?)
                """, batch_fts)
                conn.commit()
                batch_papers = []
                batch_fts = []

                elapsed = time.time() - start_time
                rate = indexed_count / elapsed
                print(f"  ⚡ Indexed: {indexed_count:,} papers | Scanned: {scanned_count:,} lines ({rate:.0f} papers/sec)")

            if max_records and indexed_count >= max_records:
                break

    # Commit remaining
    if batch_papers:
        cur.executemany("""
            INSERT OR REPLACE INTO papers (id, title, authors, categories, abstract, year, doi, journal_ref)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, batch_papers)
        cur.executemany("""
            INSERT INTO papers_fts (id, title, abstract, authors, categories)
            VALUES (?, ?, ?, ?, ?)
        """, batch_fts)
        conn.commit()

    conn.close()
    total_time = time.time() - start_time
    db_size_mb = DB_PATH.stat().st_size / (1024 * 1024)

    print("\n" + "=" * 65)
    print(f" 🎉 Indexing Complete!")
    print(f" 📚 Total Indexed: {indexed_count:,} papers in {total_time:.1f} seconds")
    print(f" 💾 Database File Size: {db_size_mb:.1f} MB")
    print(f" 📁 Saved at: {DB_PATH.resolve()}")
    print("=" * 65)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Index Kaggle arXiv Dataset into Local SQLite FTS5")
    parser.add_argument("--json", type=str, default=DEFAULT_JSON_PATH, help="Path to json file")
    parser.add_argument("--filter", type=str, default="cs.", help="Category filter (e.g. cs. for Computer Science, or empty for all)")
    parser.add_argument("--max", type=int, default=150000, help="Max records to index (default: 150,000)")
    parser.add_argument("--batch", type=int, default=10000, help="Batch size (default: 10,000)")

    args = parser.parse_args()
    index_arxiv_dataset(args.json, args.filter, args.max, args.batch)
