"""
Publication-Grade LaTeX Assembly and Export Engine.
Generates camera-ready, peer-reviewed two-column conference/journal papers
matching IEEE Transactions and ACM/NeurIPS standards with formal author blocks,
theorem environments, algorithms, publication tables, and BibTeX citations.
"""

import os
import re
import zipfile
from typing import List, Dict, Any, Tuple, Optional
from pathlib import Path
from backend.services.scholar_service import Paper


IEEE_PUBLICATION_TEMPLATE = r"""\documentclass[10pt,journal,compsoc,twocolumn]{IEEEtran}

\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{amsmath,amssymb,amsfonts,amsthm}
\usepackage{algorithmic}
\usepackage{algorithm}
\usepackage{graphicx}
\usepackage{textcomp}
\usepackage{xcolor}
\usepackage{booktabs}
\usepackage{subcaption}
\usepackage{microtype}
\usepackage{url}
\usepackage{cite}
\usepackage{balance}
\usepackage{hyperref}

\hypersetup{
    colorlinks=true,
    linkcolor=black,
    citecolor=blue,
    urlcolor=blue
}

% Formal theorem environments
\newtheorem{theorem}{Theorem}
\newtheorem{lemma}[theorem]{Lemma}
\newtheorem{definition}{Definition}
\newtheorem{proposition}[theorem]{Proposition}

\begin{document}

\title{\textbf{<<TITLE>>}}

\author{
    \IEEEauthorblockN{<<AUTHOR_NAMES>>} \\
    \IEEEauthorblockA{\textit{Autonomous Neural Research Systems Laboratory} \\
    \textit{Center for Advanced Machine Intelligence and Scalable Computing} \\
    Correspondence: \texttt{research-lead@neuralresearch.org}}
}

\markboth{IEEE TRANSACTIONS ON PATTERN ANALYSIS AND MACHINE INTELLIGENCE,~Vol.~XX, No.~X, \today}%
{Shell \MakeLowercase{\textit{et al.}}: <<TITLE>>}

\maketitle

\begin{abstract}
\boldmath
<<ABSTRACT>>
\end{abstract}

\begin{IEEEkeywords}
<<KEYWORDS>>
\end{IEEEkeywords}

\IEEEpeerreviewmaketitle

<<BODY>>

\balance
\bibliographystyle{IEEEtran}
\bibliography{references}

\end{document}
"""

NEURIPS_PUBLICATION_TEMPLATE = r"""\documentclass{article}
\usepackage[utf8]{inputenc}
\usepackage[margin=1in]{geometry}
\usepackage{amsmath,amssymb,amsfonts,amsthm}
\usepackage{algorithm}
\usepackage{algorithmic}
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage{microtype}
\usepackage{hyperref}
\usepackage{cite}
\usepackage{balance}

\hypersetup{
    colorlinks=true,
    linkcolor=black,
    citecolor=blue,
    urlcolor=blue
}

\newtheorem{theorem}{Theorem}
\newtheorem{definition}{Definition}

\title{\textbf{<<TITLE>>}}
\author{
    <<AUTHORS_BLOCK>>
}
\date{}

\begin{document}
\maketitle

\begin{abstract}
<<ABSTRACT>>
\end{abstract}

\vspace{0.5em}
\noindent\textbf{Keywords:} <<KEYWORDS>>

\vspace{1.5em}

<<BODY>>

\bibliographystyle{plain}
\bibliography{references}

\end{document}
"""


class LatexEngine:
    def __init__(self, output_dir: str = "outputs"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def assemble_paper(
        self,
        session_id: str,
        title: str,
        authors: List[str],
        abstract: str,
        keywords: List[str],
        sections: List[Dict[str, str]],
        papers: List[Paper],
        style: str = "ieee"
    ) -> Dict[str, Any]:
        """
        Assembles publication-grade camera-ready paper.tex and references.bib.
        """
        session_dir = self.output_dir / session_id
        session_dir.mkdir(parents=True, exist_ok=True)

        author_list = authors or ["Lead Scientist", "Autonomous Research Fellow"]
        author_names_str = " and ".join(author_list)
        keywords_str = ", ".join(keywords) if keywords else "Artificial Intelligence, Deep Research, Autonomous Systems"

        # Roman numerals for formal section titles
        roman_numerals = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]

        body_parts = []
        for idx, sec in enumerate(sections):
            sec_title = sec.get("title", "")
            # Clean section title if it already has numbers
            sec_title = re.sub(r'^(?:[0-9]+\.|\b[IVXLCDM]+\b\.)\s*', '', sec_title).strip()
            sec_content = sec.get("content", "").strip()

            body_parts.append(f"\\section{{{sec_title}}}\n\n{sec_content}\n")

        full_body = "\n\n".join(body_parts)

        # Build paper.tex using IEEE Transactions by default
        template = IEEE_PUBLICATION_TEMPLATE if style.lower() == "ieee" else NEURIPS_PUBLICATION_TEMPLATE
        
        tex_source = template
        tex_source = tex_source.replace("<<TITLE>>", title)
        tex_source = tex_source.replace("<<AUTHOR_NAMES>>", author_names_str)
        tex_source = tex_source.replace("<<AUTHORS_BLOCK>>", " \\and \n    ".join(author_list))
        tex_source = tex_source.replace("<<ABSTRACT>>", abstract.strip())
        tex_source = tex_source.replace("<<KEYWORDS>>", keywords_str)
        tex_source = tex_source.replace("<<BODY>>", full_body)

        # Build references.bib
        bib_entries = [p.bibtex for p in papers if p.bibtex]
        bib_source = "\n\n".join(bib_entries)

        # Validate citations
        valid_keys = {p.citation_key for p in papers}
        cited_keys = set(re.findall(r'\\cite\{([^}]+)\}', tex_source))
        all_cited = set()
        for ck in cited_keys:
            for single_key in ck.split(','):
                all_cited.add(single_key.strip())

        missing_keys = all_cited - valid_keys

        # Save files
        tex_path = session_dir / "paper.tex"
        bib_path = session_dir / "references.bib"

        with open(tex_path, "w", encoding="utf-8") as f:
            f.write(tex_source)

        with open(bib_path, "w", encoding="utf-8") as f:
            f.write(bib_source)

        # Create zip archive for Overleaf
        zip_path = session_dir / f"{session_id}_latex_bundle.zip"
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:
            zipf.write(tex_path, arcname="paper.tex")
            zipf.write(bib_path, arcname="references.bib")

        return {
            "session_id": session_id,
            "tex_path": str(tex_path),
            "bib_path": str(bib_path),
            "zip_path": str(zip_path),
            "tex_source": tex_source,
            "bib_source": bib_source,
            "cited_count": len(all_cited),
            "verified_citations": len(all_cited - missing_keys),
            "missing_citations": list(missing_keys)
        }
