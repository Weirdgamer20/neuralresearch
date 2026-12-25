<div align="center">
  <img src="frontend/logo.jpg" alt="NeuralResearch Logo" width="120" style="border-radius: 18px;" />
  <h1>NeuralResearch: Autonomous Academic Deep Researcher & Paper Generator</h1>
</div>

NeuralResearch is a production-grade autonomous research system designed to emulate how senior human scientists conduct comprehensive academic research and draft publication-ready manuscripts (NeurIPS, ICML, IEEE Transactions, ACM Computing Surveys, Nature/Science).

---

## 🌟 Key Capabilities

1. **Multi-Agent Deep Research Pipeline**:
   - **Stage 1 (Problem Deconstruction)**: Formulates formal Research Questions (RQs), identifies theoretical boundaries, and expands multi-faceted search queries.
   - **Stage 2 (Scholarly Literature Retrieval)**: Queries live scholarly APIs (**arXiv XML API**, **CrossRef Works API**, **Semantic Scholar**) for authentic peer-reviewed literature.
   - **Stage 3 (Deep Reading & Literature Matrix)**: Synthesizes core methodologies, quantitative benchmarks, conflicting findings, and isolates the central research gap.
   - **Stage 4 (Outline Architecture)**: Designs an exhaustive publication-grade outline and allocates verified citation keys to specific sections.
   - **Stage 5 (High-Rigor Academic Drafting)**: Writes section-by-section using authentic scholarly diction, formal LaTeX equations (`\begin{equation}`), and structured tables (`\begin{table}`).
   - **Stage 6 (Conference Peer Review)**: Conducts a blind meta-review assessing technical soundness, literature grounding, and mathematical clarity.
   - **Stage 7 (LaTeX & BibTeX Assembly)**: Validates citation cross-references and packages a complete Overleaf-ready `.zip` bundle.

2. **Zero-Hallucination Citation Guarantee**:
   - In-text `\cite{...}` commands strictly reference authentic papers retrieved from arXiv and CrossRef during the session.

3. **Modern Interactive Workstation**:
   - **Live SSE Telemetry**: Real-time progress stepper, agent thoughts, and drafting status.
   - **Academic Paper Preview**: Typeset with Crimson Pro / Computer Modern styling and live KaTeX mathematical equation rendering.
   - **Raw LaTeX (.tex) & BibTeX (.bib) Views**: With one-click copy to clipboard.
   - **Export Options**: Download complete `.zip` bundle (ready for Overleaf) or Print/Save as camera-ready PDF.

---

## 🚀 Quick Start

### 1. Requirements & Setup
The project uses the pre-configured virtual environment in `.venv`:

```bash
# Optional: Set your Gemini API key in your environment or in a .env file
# (You can also enter it directly into the web UI Settings modal)
set GEMINI_API_KEY=your_gemini_api_key_here
```

Get a free Gemini API key from [Google AI Studio](https://aistudio.google.com/app/api-keys).

### 2. Launch the Web Workstation
Run the launcher:

```bash
.\.venv\Scripts\python run.py
```

Then open your browser at **[http://127.0.0.1:8000](http://127.0.0.1:8000)**.

### 3. Headless CLI Mode (Optional)
You can also launch research sessions directly from your terminal:

```bash
.\.venv\Scripts\python run.py --cli --topic "Scalable inference-time reasoning architectures in multi-agent LLM systems" --venue "NeurIPS/ICML"
```

---

## 📂 Project Structure

```
neuralresearch/
├── backend/
│   ├── app.py                     # FastAPI application & SSE streaming
│   ├── agents/
│   │   ├── question_analyst.py    # RQ formulation & query expansion
│   │   ├── literature_retriever.py# arXiv & CrossRef live scholar search
│   │   ├── deep_reader.py         # Literature matrix & gap analysis
│   │   ├── outline_architect.py   # Publication structure & citation allocation
│   │   ├── academic_writer.py     # Rigorous section-by-section LaTeX authoring
│   │   ├── peer_reviewer.py       # Conference-grade review & citation check
│   │   └── orchestrator.py        # Pipeline coordinator & SSE generator
│   └── services/
│       ├── ai_client.py           # Unified client with Google GenAI SDK
│       ├── scholar_service.py     # Academic paper retriever & BibTeX generator
│       └── latex_compiler.py      # LaTeX assembler, validator & zip packager
├── frontend/
│   ├── index.html                 # Academic workstation interface
│   ├── style.css                  # Dark/light theme & printable academic typography
│   └── app.js                     # Real-time SSE streaming & KaTeX math rendering
├── outputs/                       # Saved sessions, paper.tex, references.bib, and zip archives
├── tests/
│   └── test_system.py             # Automated unit tests
├── requirements.txt
├── run.py                         # Single launcher
└── README.md
```

---

## 🧪 Testing

Run the automated test suite:

```bash
.\.venv\Scripts\python -m unittest discover tests
```
