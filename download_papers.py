"""
On-Demand arXiv Paper Downloader.
Downloads free full-text PDFs directly from arXiv into a local folder.
No AWS account or S3 requester-pays fees required.
"""

import os
import re
import sys
import argparse
import asyncio
from pathlib import Path
import httpx

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).parent))

from backend.services.scholar_service import ScholarService, Paper


async def download_arxiv_pdf(arxiv_id_or_url: str, output_dir: Path, client: httpx.AsyncClient) -> bool:
    """Downloads a single arXiv PDF given an ID or URL."""
    # Extract clean arXiv ID (e.g., '1706.03762' or '2401.12345')
    clean_id = arxiv_id_or_url.strip()
    clean_id = re.sub(r'^https?://arxiv\.org/(?:abs|pdf)/', '', clean_id)
    clean_id = re.sub(r'\.pdf$', '', clean_id)

    pdf_url = f"https://arxiv.org/pdf/{clean_id}.pdf"
    target_path = output_dir / f"{clean_id.replace('/', '_')}.pdf"

    if target_path.exists():
        print(f"  ✓ Already downloaded: {target_path.name}")
        return True

    try:
        print(f"  ⬇ Downloading: {pdf_url} ...")
        resp = await client.get(pdf_url, follow_redirects=True, timeout=30.0)
        if resp.status_code == 200 and len(resp.content) > 1000:
            with open(target_path, "wb") as f:
                f.write(resp.content)
            size_mb = len(resp.content) / (1024 * 1024)
            print(f"  ✓ Saved {target_path.name} ({size_mb:.2f} MB)")
            return True
        else:
            print(f"  ❌ Failed to download {clean_id}: HTTP {resp.status_code}")
    except Exception as e:
        print(f"  ❌ Error downloading {clean_id}: {e}")

    return False


async def download_papers_by_topic(topic: str, max_papers: int, output_dir: Path):
    """Searches arXiv for a topic and downloads the full-text PDFs."""
    print("=" * 65)
    print(f" 🔍 Searching arXiv for: \"{topic}\"")
    print(f" 📂 Destination: {output_dir.resolve()}")
    print("=" * 65)

    output_dir.mkdir(parents=True, exist_ok=True)
    scholar = ScholarService()
    papers = await scholar.search_arxiv(topic, max_results=max_papers)

    if not papers:
        print("No papers found matching query.")
        return

    print(f"Found {len(papers)} papers on arXiv. Starting PDF downloads...\n")

    headers = {
        "User-Agent": "NeuralResearch/1.0 (Academic PDF Downloader; mailto:contact@neuralresearch.local)"
    }

    async with httpx.AsyncClient(headers=headers) as client:
        success_count = 0
        for idx, p in enumerate(papers, 1):
            print(f"[{idx}/{len(papers)}] {p.title}")
            print(f"    Authors: {', '.join(p.authors[:2])} ({p.year})")
            # Extract id from URL
            if "/abs/" in p.url:
                arxiv_id = p.url.split("/abs/")[-1]
            else:
                arxiv_id = p.url

            success = await download_arxiv_pdf(arxiv_id, output_dir, client)
            if success:
                success_count += 1
            # Rate limit polite pause
            await asyncio.sleep(1.0)

    print("\n" + "=" * 65)
    print(f" 🎉 Completed! Downloaded {success_count}/{len(papers)} full-text PDFs.")
    print(f" 📁 Saved in: {output_dir.resolve()}")
    print("=" * 65)


def main():
    parser = argparse.ArgumentParser(description="Free arXiv On-Demand PDF Downloader")
    parser.add_argument("--topic", type=str, help="Search query or research topic")
    parser.add_argument("--count", type=int, default=5, help="Number of papers to download (default: 5)")
    parser.add_argument("--ids", nargs="+", help="Specific arXiv IDs to download (e.g., 1706.03762 2303.08774)")
    parser.add_argument("--output", type=str, default="downloaded_papers", help="Output directory")

    args = parser.parse_args()
    out_dir = Path(args.output)

    if args.ids:
        async def run_ids():
            out_dir.mkdir(parents=True, exist_ok=True)
            headers = {"User-Agent": "NeuralResearch/1.0"}
            async with httpx.AsyncClient(headers=headers) as client:
                for aid in args.ids:
                    await download_arxiv_pdf(aid, out_dir, client)
                    await asyncio.sleep(1.0)
        asyncio.run(run_ids())
    elif args.topic:
        asyncio.run(download_papers_by_topic(args.topic, args.count, out_dir))
    else:
        # Default interactive test
        print("Please provide --topic \"Your topic\" or --ids <arxiv_id_1> <arxiv_id_2>")
        print("Example: python download_papers.py --topic \"deep reinforcement learning\" --count 3")


if __name__ == "__main__":
    main()
