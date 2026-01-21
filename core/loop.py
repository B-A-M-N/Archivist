from core import planner, search, crawler, chunker, embeddings, index, retriever, synth, critic
import time
import concurrent.futures
import threading
from collections import deque
import json
import re

class ResearchState:
    def __init__(self, objective):
        self.objective = objective
        self.plan = [] # List of dicts: {'title': str, 'goal': str}
        self.sections = {} # Map title -> content
        self.source_registry = {} # URL -> ID
        self.source_usage = {}    # ID -> Count (Global)
        self.source_summaries = {} # ID -> Dense Summary
        self.next_source_id = 1

def fill_data_gaps(state, section_title, section_goal):
    """
    Hunter-Seeker Routine: Aggressively finds missing data by broadening the search.
    """
    print(f"[\U0001f52d] Hunter-Seeker Triggered for: {section_title}")
    
    # Strategy: Broaden search to find reviews, experimental data, and major labs
    queries = [
        f"{section_title} experimental data {state.objective}",
        f"{section_title} performance metrics",
        f"{section_title} review article 2024 2025",
        f"{section_title} failure modes",
        f"{section_title} contradictions"
    ]
    
    new_urls = set()
    for q in queries:
        try:
            print(f"[H-S SEARCH] {q}")
            # Relaxed max_results for the hunt
            urls = search.search_web(f"{q} (site:arxiv.org OR site:edu OR site:gov OR filetype:pdf)", max_results=8)
            for u in urls:
                if u not in state.source_registry:
                    new_urls.add(u)
        except: pass
        
    # Ingest
    for url in list(new_urls)[:6]:
        try:
            if url not in state.source_registry:
                sid = f"S{state.next_source_id}"
                state.source_registry[url] = sid
                state.next_source_id += 1
            sid = state.source_registry[url]
            
            html = crawler.fetch_url(url)
            if html:
                text = crawler.extract_text(html)
                if len(text) > 300:
                    state.source_summaries[sid] = synth.summarize_source(text, url)
                    chunks = chunker.chunk_text(text)
                    embs = embeddings.get_embeddings_batch(chunks)
                    metadatas = [{"source": url, "text": c, "global_id": sid} for c in chunks]
                    index.add_chunks(chunks, embs, metadatas)
                    print(f"[PASS] Ingested: [{sid}] {url}")
        except Exception as e: print(f"[FAIL] {url}: {e}")
            
    return True

def execute_section_cycle(state, section_index, is_patching=False, patch_instruction=None):
    if section_index >= len(state.plan):
        return None
        
    section = state.plan[section_index]
    title = section['title']
    goal = patch_instruction if is_patching else section['goal']
    
    print(f"[*] Processing Section {section_index+1}/{len(state.plan)}: {title}")
    
    # 1. Targeted Search
    queries = planner.generate_section_queries(title, goal, state.objective)
    new_urls = set()
    for q in queries[:3]:
        try:
            enhanced_q = f"{q} (site:arxiv.org OR site:edu OR site:gov OR filetype:pdf)"
            print(f"[SEARCH] Searching: {enhanced_q}")
            urls = search.search_web(enhanced_q, max_results=8)
            for u in urls:
                u_l = u.lower()
                # Expanded Whitelist
                is_academic = any(x in u_l for x in ['.edu', '.gov', 'arxiv.org', 'nature.com', 'science.org', 'aps.org', 'phys.org', 'sciencedirect.com', 'springer.com', 'ieee.org', 'acm.org', 'jstor.org', 'royalsocietypublishing.org', 'pnas.org', 'iop.org', 'wiley.com', 'elsevier.com', 'quantamagazine.org', 'sciencedaily.com', 'technologyreview.com', 'research.google', 'ibm.com', 'microsoft.com'])
                
                # Strict Junk Filter
                is_junk = any(x in u_l for x in ['whatsapp', 'cocaine', 'recovery', 'wiki', 'game', 'store', 'apps', 'keyword', 'github', 'finance', 'moon', 'spirit', 'soul', 'consciousness', 'healing', 'podcast', 'blog', 'medium.com', 'tripadvisor', 'youtube', 'tiktok', 'linkedin', 'facebook', 'instagram', 'twitter', 'x.com', 'pinterest'])
                
                if is_academic and not is_junk:
                    if u not in state.source_registry: new_urls.add(u)
        except: pass
            
    # 2. Ingest
    for url in list(new_urls)[:6]:
        try:
            if url not in state.source_registry:
                sid = f"S{state.next_source_id}"
                state.source_registry[url] = sid
                state.next_source_id += 1
            sid = state.source_registry[url]
            
            html = crawler.fetch_url(url)
            if html:
                text = crawler.extract_text(html)
                if len(text) > 300:
                    state.source_summaries[sid] = synth.summarize_source(text, url)
                    chunks = chunker.chunk_text(text)
                    embs = embeddings.get_embeddings_batch(chunks)
                    metadatas = [{"source": url, "text": c, "global_id": sid} for c in chunks]
                    index.add_chunks(chunks, embs, metadatas)
                    print(f"[PASS] Ingested: [{sid}] {url}")
        except: pass

    # 3. Retrieve Context
    q_emb = embeddings.get_embedding(f"{state.objective}: {title} {goal}")
    raw_docs = retriever.search(q_emb, top_k=50)
    
    diverse_docs = []
    for d in raw_docs:
        src_url = d['metadata']['source']
        sid = state.source_registry.get(src_url)
        if sid:
            d['global_id'] = sid
            usage = state.source_usage.get(sid, 0)
            if usage < 5: 
                diverse_docs.append(d)
                state.source_usage[sid] = usage + 1
            
    # 4. Write Section
    previous_context = ""
    for i in range(section_index):
        prev_title = state.plan[i]['title']
        if prev_title in state.sections:
            previous_context += f"\n{state.sections[prev_title]}\n"

    section_content = synth.write_section(
        title, 
        goal, 
        diverse_docs[:20], 
        previous_context,
        summaries=state.source_summaries
    )
    
    # 5. Hunter-Seeker Gap Filling
    if "Specific empirical data for this sub-topic was not found" in section_content:
        print("[!] Data Gap Detected. Initiating Hunter-Seeker Protocol...")
        fill_data_gaps(state, title, goal)
        
        # Re-Retrieve with new data
        q_emb = embeddings.get_embedding(f"{state.objective} {title} experimental data")
        raw_docs = retriever.search(q_emb, top_k=60)
        diverse_docs = [] 
        for d in raw_docs:
            src_url = d['metadata']['source']
            sid = state.source_registry.get(src_url)
            if sid:
                d['global_id'] = sid
                diverse_docs.append(d)
        
        print("[*] Re-writing section with Hunter-Seeker data...")
        section_content = synth.write_section(
            title, 
            goal, 
            diverse_docs[:25], 
            previous_context,
            summaries=state.source_summaries
        )

    state.sections[title] = section_content
    return True

def finalize_report(state, subj):
    """
    Consolidates all sections and patches into a seamless narrative.
    """
    print("[*] Performing Final Editorial Polish...")
    
    raw_draft = ""
    for section in state.plan:
        if section['title'] in state.sections:
            raw_draft += f"\n\n## {section['title']}\n{state.sections[section['title']]}"
            
    # Use LLM to smooth transitions if needed, but for now we trust the modular write.
    # We primarily strip the internal "SUPPLEMENTAL AUDIT" headers to make it seamless.
    final_body = raw_draft.replace("### SUPPLEMENTAL AUDIT:", "### Further Analysis:")
    
    # Generate Bibliography
    biblio = "\n\n## DATA ORIGINS\n"
    sorted_sources = sorted(state.source_registry.items(), key=lambda x: int(x[1][1:]))
    for url, sid in sorted_sources:
        biblio += f"- [{sid}] {url}\n"
        
    return f"# RESEARCH REPORT: {subj}\n\n{final_body}{biblio}"

def run_research(objective: str):
    match = re.search(r"Objective:\s*(.*?)(?:\n|$)", objective, re.IGNORECASE)
    subj = match.group(1).strip() if match else objective.splitlines()[0][:100].strip()
    subj = re.sub(r"[.,;]$", "", subj)
    
    state = ResearchState(subj)
    index.clear_index()
    print(f"[*] Researching: '{subj}'")
    state.plan = planner.plan_outline(subj)
    
    # 1. Execute Main Plan
    for i in range(len(state.plan)):
        execute_section_cycle(state, i)
    
    # 2. Active Adversarial Audit (Patching Cycle)
    print("[*] Initiating Active Adversarial Audit...")
    audit = critic.critique_answer(subj, finalize_report(state, subj)) # Use draft report for audit
    
    if audit.get('needs_more_info'):
        print(f"[!] Audit critique: {audit.get('critique')[:100]}...")
        missing = audit.get('missing_topics', [])
        for m in missing:
            # Find best section to patch
            best_section_idx = -1
            best_overlap = 0
            for i, section in enumerate(state.plan):
                overlap = sum(1 for w in m.split() if w.lower() in section['title'].lower())
                if overlap > best_overlap:
                    best_overlap = overlap
                    best_section_idx = i
            
            if best_section_idx == -1:
                # Find index of "Unknowns"
                for i, s in enumerate(state.plan):
                    if "Unknowns" in s['title']:
                        best_section_idx = i
                        break
            
            if best_section_idx != -1:
                print(f"[*] Patching Section {best_section_idx+1} based on Audit...")
                # To support "Seamless", we need to UPDATE state.sections[title].
                # We simply re-run the cycle, which overwrites state.sections[title] with new content
                # that incorporates the patch_instruction (goal)
                execute_section_cycle(state, best_section_idx, is_patching=True, patch_instruction=m)

    # 3. Final Polish & Assembly
    return {"answer": finalize_report(state, subj), "sources": list(state.source_registry.keys()), "steps": len(state.plan)}