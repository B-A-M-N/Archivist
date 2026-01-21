from fastembed import TextEmbedding
import hashlib
from core.config import EMBEDDING_MODEL

# Initialize FastEmbed model (lazy loading)
_MODEL_INSTANCE = None

def get_model():
    global _MODEL_INSTANCE
    if _MODEL_INSTANCE is None:
        # Use a lightweight, high-performance model. 
        # "nomic-ai/nomic-embed-text-v1.5" is excellent but "BAAI/bge-small-en-v1.5" is faster.
        # Let's stick to the user's preference for 'nomic' if possible, or a standard fast one.
        # fastembed default is 'BAAI/bge-small-en-v1.5'.
        _MODEL_INSTANCE = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")
    return _MODEL_INSTANCE

# Simple local cache to prevent redundant embedding of the same text
_EMBEDDING_CACHE = {}

def get_embedding(text: str) -> list[float]:
    """
    Generate embeddings for a single string using FastEmbed.
    """
    # Create a hash of the text for the cache key
    text_hash = hashlib.md5(text.encode('utf-8')).hexdigest()
    
    if text_hash in _EMBEDDING_CACHE:
        return _EMBEDDING_CACHE[text_hash]
    
    model = get_model()
    # FastEmbed returns a generator, we take the first item
    embedding = list(model.embed([text]))[0].tolist()
    
    _EMBEDDING_CACHE[text_hash] = embedding
    return embedding

def get_embeddings_batch(texts: list[str]) -> list[list[float]]:
    """
    Generate embeddings for a batch of texts using FastEmbed.
    """
    if not texts:
        return []
        
    # Check cache first to avoid re-computing
    hashes = [hashlib.md5(t.encode('utf-8')).hexdigest() for t in texts]
    
    # Identify missing indices
    missing_indices = []
    missing_texts = []
    
    results = [None] * len(texts)
    
    for i, h in enumerate(hashes):
        if h in _EMBEDDING_CACHE:
            results[i] = _EMBEDDING_CACHE[h]
        else:
            missing_indices.append(i)
            missing_texts.append(texts[i])
            
    if missing_texts:
        model = get_model()
        # FastEmbed handles batching efficiently on CPU
        new_embeddings = list(model.embed(missing_texts))
        
        for idx, emb in zip(missing_indices, new_embeddings):
            emb_list = emb.tolist()
            _EMBEDDING_CACHE[hashes[idx]] = emb_list
            results[idx] = emb_list
            
    return results