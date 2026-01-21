from core.search import search_web

print("Testing search...")
results = search_web("Quantum Mechanics", max_results=3)
print(f"Results found: {len(results)}")
print(results)
