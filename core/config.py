import os

# Models
LLM_MODEL = "rnj-1:8b-cloud"
EMBEDDING_MODEL = "nomic-embed-text"

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORAGE_DIR = os.path.join(BASE_DIR, "storage")
INDEX_DIR = os.path.join(STORAGE_DIR, "index")
RAW_DOCS_DIR = os.path.join(STORAGE_DIR, "raw_docs")

# Settings
# Settings (Character-based)
CHUNK_SIZE = 2000
CHUNK_OVERLAP = 300
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
