# Archivist

A local-only, agentic deep research engine designed to rival high-end cloud research systems. Powered by FastEmbed, ChromaDB, and Ollama.

## Key Features

- **Agentic Graph Architecture**: Moves beyond linear loops. Uses a dynamic state machine to manage research tasks, including section-by-section drafting and targeted gap-filling.
- **Hunter-Seeker Protocol**: Actively detects information gaps during synthesis. If data is missing, the agent autonomously broadens its search strategy to find primary literature, review articles, and experimental benchmarks.
- **Epistemic Integrity**:
    - **Strict Domain Whitelisting**: "Ivory Tower" filtering ensures data is only ingested from academic (.edu, .gov, ArXiv) and high-fidelity technical sources.
    - **Global Citation Registry**: Stable, traceable citation IDs ([S1], [S2]) persist across the entire report.
    - **Context Pinning**: Prompts are hardened to prevent the LLM from using internal training data for metrics; it is restricted to verbatim evidence snippets.
- **High-Performance Pipeline**:
    - **FastEmbed**: 10x faster local vector generation and cross-encoder reranking.
    - **PDF Support**: Integrated `pypdf` parsing for deep access to academic papers.
    - **Aggressive Cleanup**: Advanced boilerplate stripping to maximize token density.

## Planned Features

- **Code-Aware Research**: Specialized agentic routines for technical codebase analysis.
- **AST Integration**: Deep structural understanding of source code via Abstract Syntax Tree (AST) parsing to map logic flows and dependencies.
- **Project Context Ingestion**: Ability to include local project files and internal documentation as primary evidence for code-related research tasks.

## Architecture

- **Loop (The Brain)**: Manages `ResearchState`, coordinates section cycles, and handles the Hunter-Seeker recovery.
- **Planner (The Architect)**: Generates research outlines and anchors search queries to the core subject to prevent context drift.
- **Crawler (The Scouter)**: Browser-mimicking fetcher with PDF support and academic whitelisting.
- **Synthesis (The Writer)**: Modular, section-based synthesis using a Scholarly Archivist persona for dense, list-free prose.
- **Critic (The Auditor)**: Performs brutal gap analysis, triggering recursive patching cycles for missing technical data.

## Setup

1. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Ollama Configuration:**
   Ensure the following model is available:
   - `rnj-1:8b-cloud` (for reasoning and synthesis)

## Usage

Run the primary research terminal:

```bash
python3 main.py
```

Enter your research objective (e.g., "Develop a rigorous understanding of Quantum Mechanics") and type `END` on a new line to initiate the protocol.

---
*Note: This system runs entirely locally. No data leaves your machine.*