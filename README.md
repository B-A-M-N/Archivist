# Archivist

A local-only, agentic deep research engine. Runs entirely on your machine — no cloud APIs, no data leaving your system.

Powered by FastEmbed, ChromaDB, and Ollama.

---

## What It Does

Archivist doesn't just search and summarize. It conducts structured research investigations:

1. **Plans** a research outline with competing definitions and evidence hierarchies
2. **Crawls** academic and technical sources (.edu, .gov, ArXiv) with PDF support
3. **Synthesizes** section-by-section reports with tracked citations `[S1]`, `[S2]`, etc.
4. **Critiques** its own output, detects information gaps, and recursively re-searches until satisfied

Think of it as a research assistant that writes dense, citation-backed reports — not blog posts.

---

## Prerequisites

- **Python 3.10+**
- **Ollama** running locally with:
  - `rnj-1:8b-cloud` — reasoning and synthesis (configured in `core/config.py`)
  - `nomic-embed-text` — embedding generation

```bash
ollama pull rnj-1:8b-cloud
ollama pull nomic-embed-text
```

---

## Installation

```bash
git clone https://github.com/B-A-M-N/Archivist.git
cd Archivist
pip install -r requirements.txt
```

---

## Usage

### CLI Mode

```bash
python3 main.py
```

Enter your research objective, then type `END` on a new line to start:

```
> Provide a rigorous technical analysis of RISC-V vector extensions
> END
```

The agent will display its plan, then work through each section — searching, synthesizing, and self-critiquing until the report is complete.

### API Mode

Archivist includes a FastAPI server for programmatic access:

```bash
uvicorn server:app --host 127.0.0.1 --port 8000
```

```bash
curl -X POST http://127.0.0.1:8000/research \
  -H "Content-Type: application/json" \
  -d '{"question": "Explain zero-knowledge proofs", "max_iterations": 3}'
```

---

## Architecture

```
main.py → ui/cli.py → core/loop.py
                            │
              ┌─────────────┼─────────────┐
              ▼             ▼             ▼
        core/planner   core/crawler   core/critic
        (outline)     (fetch + PDF)  (gap analysis)
              │             │             │
              ▼             ▼             ▼
        core/synth    core/chunker    (recursive
        (writing)     core/embeddings  re-search)
                      core/retriever
```

| Module | Role |
|---|---|
| `core/loop.py` | Research state machine — coordinates the full investigation lifecycle |
| `core/planner.py` | Generates structured research outlines with section goals |
| `core/crawler.py` | Browser-mimicking fetcher with academic whitelisting and PDF parsing |
| `core/chunker.py` | Splits retrieved documents into overlapping chunks for embedding |
| `core/embeddings.py` | Vector generation via FastEmbed with cross-encoder reranking |
| `core/index.py` | ChromaDB vector store management |
| `core/retriever.py` | Semantic search across the indexed corpus |
| `core/synth.py` | Section-by-section synthesis with citation tracking |
| `core/critic.py` | Gap detection and recursive patching — triggers re-search when sections are thin |
| `core/llm.py` | Ollama client with context limits and safety clipping |

---

## Key Design Decisions

**Agentic Graph, Not Linear Loop** — ResearchState tracks sections, sources, and citations as a mutable graph. The agent can revisit any section, branch into sub-queries, or escalate search strategy when gaps are detected.

**Hunter-Seeker Protocol** — The Critic doesn't just score output. It identifies specific missing evidence types (primary literature, benchmarks, counterarguments) and triggers targeted re-crawls with adjusted queries.

**Epistemic Integrity** — Sources are whitelisted to academic/technical domains. Citations use stable IDs that persist across the full report. The LLM is context-pinned to use only retrieved evidence, not training data.

**Zero Telemetry** — All telemetry is disabled at import time. No data leaves your machine. ChromaDB runs embedded, not as a server.

---

## Configuration

Edit `core/config.py` to change:

- `LLM_MODEL` — The reasoning model (default: `rnj-1:8b-cloud`)
- `EMBEDDING_MODEL` — Embedding model (default: `nomic-embed-text`)
- `CHUNK_SIZE` / `CHUNK_OVERLAP` — Document chunking parameters
- `STORAGE_DIR` — Where the vector index and raw docs are stored

---

## Planned

- Code-aware research with AST analysis
- Project context ingestion for codebase investigations
- Multi-agent parallel search strategies

---

*This system runs entirely locally. No data leaves your machine.*
