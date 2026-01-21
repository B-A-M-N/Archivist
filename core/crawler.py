import requests
from bs4 import BeautifulSoup
from core.config import USER_AGENT

import requests
from bs4 import BeautifulSoup
from core.config import USER_AGENT
import io
import pypdf

def fetch_url(url: str) -> str:
    """
    Fetches the content of a URL and returns the text.
    Returns None if the request fails.
    """
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
        "Sec-Fetch-Dest": "document",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Site": "none",
        "Sec-Fetch-User": "?1",
        "Cache-Control": "max-age=0",
    }
    
    try:
        session = requests.Session()
        response = session.get(url, headers=headers, timeout=20, allow_redirects=True)
        response.raise_for_status()
        
        # Check if it's a PDF
        content_type = response.headers.get('Content-Type', '').lower()
        if 'application/pdf' in content_type or url.lower().endswith('.pdf'):
            try:
                # Parse PDF
                pdf_file = io.BytesIO(response.content)
                reader = pypdf.PdfReader(pdf_file)
                text = ""
                for page in reader.pages:
                    text += page.extract_text() + "\n"
                return text
            except Exception as pdf_err:
                print(f"Error parsing PDF {url}: {pdf_err}")
                return None
                
        return response.text
    except Exception as e:
        # print(f"Error fetching {url}: {e}") # Silence the spammy error logs for now
        return None

def extract_text(html: str) -> str:
    """
    Extracts visible text from HTML content, cleaning up scripts and styles.
    Filters out noisy content based on junk keywords.
    """
    if not html:
        return ""
        
    soup = BeautifulSoup(html, "html.parser")
    
    # Remove unwanted tags
    for tag in soup(["script", "style", "nav", "footer", "iframe", "noscript", "header", "aside", "form", "button", "label", "svg"]):
        tag.decompose()
        
    # Focus on main content if possible
    main_content = soup.find('main') or soup.find('article') or soup.find('div', id='content') or soup.find('div', class_='content') or soup
    text = main_content.get_text(separator="\n")
    
    # Clean up whitespace
    lines = (line.strip() for line in text.splitlines())
    chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
    cleaned_text = '\n'.join(chunk for chunk in chunks if len(chunk) > 20) # Filter very short fragments
    
    # Aggressive boilerplate stripping
    junk_lines = ["log in", "sign up", "privacy policy", "cookie policy", "subscribe", "related articles", "follow us on", "more from", "recommended for you", "read more", "terms of service", "accessibility"]
    filtered_lines = []
    skip_rest = False
    for line in cleaned_text.split('\n'):
        l_lower = line.lower()
        if any(j in l_lower for j in ["related topics", "most read", "editors' picks", "footer", "sidebar", "navigation"]):
            skip_rest = True
        if skip_rest: continue
        
        if len(line.split()) < 5 and any(j in l_lower for j in junk_lines):
            continue
        filtered_lines.append(line)
    
    return '\n'.join(filtered_lines)
