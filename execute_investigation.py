from core.loop import run_research
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
import sys

console = Console()

PROMPT = """
You are conducting an exhaustive research investigation, not a summary or a blog post.

Treat this as an adversarial truth-seeking exercise.

Objective: Develop a rigorous, falsifiable understanding of Quantum Mechanics, including what is known, what is uncertain, what is likely wrong, and what people assume is true without sufficient evidence.

Instructions:

Begin by defining the topic precisely. Explicitly state multiple competing definitions if they exist, and identify which communities or disciplines use each definition.

Trace the historical development of the idea:

When did it first emerge?

What problem was it originally trying to solve?

How has its meaning or usage drifted over time?

Identify the strongest empirical evidence for the core claims.

Separate direct evidence from indirect inference.

Note sample sizes, methodologies, and known limitations.

Identify the strongest evidence against the core claims.

Include failed replications, negative results, and credible critiques.

Highlight where incentives, funding, or ideology may distort conclusions.

Map the current landscape of expert disagreement:

Who disagrees with whom?

What assumptions differ?

Are disagreements empirical, methodological, or philosophical?

Explicitly list unknowns and open problems.

What questions cannot currently be answered?

What data would actually resolve these uncertainties?

Identify common misconceptions, oversimplifications, and cargo-cult versions of the idea found in popular discourse or industry practice.

Evaluate real-world applications:

Where does this work well?

Where does it fail silently?

What edge cases break it?

Propose at least three testable hypotheses or experiments that could meaningfully advance understanding of the topic.

Conclude with a sober assessment:

What can we confidently say is true?

What is probably true but unproven?

What is likely false despite popularity?

Constraints:

Avoid motivational language and hype.

Flag speculation explicitly.

Prefer primary sources, mechanisms, and first principles.

If information is missing or unreliable, say so plainly.

Output style: Clear, structured, analytical. No fluff. No salesmanship.
"""

def on_progress(msg):
    console.print(f"[dim green]>> {msg}[/]")

console.print("[bold green]INITIATING ADVERSARIAL PROTOCOL: QUANTUM MECHANICS[/]")

try:
    result = run_research(PROMPT, max_iterations=3, on_progress=on_progress)
    
    console.print("\n" + "="*80 + "\n")
    console.print(Panel(Markdown(result["answer"]), title="[bold green]FINAL INTELLIGENCE REPORT[/]", border_style="green"))
    
    if result["sources"]:
        console.print("\n[bold green]DATA ORIGINS:[/]")
        for s in result["sources"]:
            console.print(f"[dim]- {s}[/]")
            
except Exception as e:
    console.print(f"[bold red]FATAL ERROR during execution: {e}[/]")
    import traceback
    traceback.print_exc()
