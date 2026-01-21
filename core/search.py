import warnings
warnings.filterwarnings("ignore")
from ddgs import DDGS

def search_web(query: str, max_results: int = 5):
    """
    Search the web using DuckDuckGo.
    """
    results = []
    try:
        with DDGS() as ddgs:
            # Use the 'text' method which is the current standard
            search_results = ddgs.text(query, max_results=max_results)
            for r in search_results:
                results.append(r['href'])
    except Exception:
        pass
    return results