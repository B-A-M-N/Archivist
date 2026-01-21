import json
import re
from core.llm import generate, extract_json

OUTLINE_PROMPT = """
[SYSTEM: RESEARCH ARCHITECT]
Create a rigorous research outline for: {subject}
Focus on empirical anomalies, quantitative contradictions, and recent (post-2020) experimental data. 
Avoid generic textbook definitions or high-level summaries.
Prioritize:
1. Measured deviations from expected values.
2. Direct conflicts between recent high-impact papers.
3. Specific experimental parameters (p-values, sigma, coherence times).
Return JSON:
{{
    "outline": [
        {{"title": "Section Title", "goal": "Identify specific anomalies/data points to find..."}},
        ...
    ]
}}
"""

QUERY_PROMPT = """
[SYSTEM: SEARCH ENGINEER]
Generate 3 highly specific search queries to find evidence for:
SUBJECT: {subject}
SECTION: {title}
GOAL: {goal}

CONSTRAINT: Every query MUST include the SUBJECT terms.
PRIORITIZE: "Empirical Data", "Benchmarks", "Performance Metrics", "Recent Anomalies".
FORBIDDEN: "Consciousness", "Spirituality", "Mysticism", "Healing", "Fringe".
Focus on finding primary sources (PDFs, ArXiv, datasets) and Standard Model consensus/anomalies.
Return JSON: {{"queries": ["{subject} query1", "{subject} query2", "{subject} query3"]}}
"""

def plan_outline(subject: str):
    # Strict Adherence to the User's "Adversarial Protocol" Structure
    # We ignore the LLM's creative outline and force the Prompt's logical arc.
    return [
        {"title": "I. Precise Definition & Usage", "goal": "Define the topic, identify competing definitions, and map usage across disciplines."},
        {"title": "II. Historical Trace", "goal": "Trace emergence, original problem solving, and drift in meaning over time."},
        {"title": "III. Strongest Empirical Evidence", "goal": "Identify direct vs indirect evidence, sample sizes, and methodologies."},
        {"title": "IV. Evidence Against & Critiques", "goal": "Map failed replications, negative results, and funding/incentive distortions."},
        {"title": "V. Expert Disagreement", "goal": "Map who disagrees with whom, differing assumptions, and methodological conflicts."},
        {"title": "VI. Unknowns & Open Problems", "goal": "List currently unanswerable questions and data needed to resolve them."},
        {"title": "VII. Misconceptions & Cargo-Cults", "goal": "Identify oversimplifications and industry/popular myths."},
        {"title": "VIII. Real-World Applications & Failures", "goal": "Evaluate where it works, where it fails silently, and edge cases."},
        {"title": "IX. Proposed Hypotheses", "goal": "Propose 3 testable experiments to advance understanding."},
        {"title": "X. Sober Assessment", "goal": "Classify claims into: Confidently True, Probable but Unproven, Likely False."}
    ]

def generate_section_queries(title: str, goal: str, subject: str = "Research Topic"):
    """
    Generates search queries anchored to the main subject.
    """
    try:
        prompt = QUERY_PROMPT.format(title=title, goal=goal, subject=subject)
        response = generate(prompt=prompt, format='json')
        data = json.loads(extract_json(response))
        queries = data.get('queries', [])
        
        # Double-Safety: Prepend subject if missing
        anchored_queries = []
        for q in queries:
            if subject.lower() not in q.lower():
                anchored_queries.append(f"{subject} {q}")
            else:
                anchored_queries.append(q)
                
        return anchored_queries if anchored_queries else [f"{subject} {title}", f"{subject} evidence"]
    except:
        return [f"{subject} {title} analysis", f"{subject} {title} evidence"]

# Legacy support
def plan_research(question: str):
    return {"keywords": [question]}
