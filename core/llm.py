import re
import ollama
import json
from core.config import LLM_MODEL, EMBEDDING_MODEL

def generate(prompt: str, system_prompt: str = None, model: str = LLM_MODEL, format: str = None, options: dict = None):
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt[:10000]})
    
    default_options = {
        "num_ctx": 12288,
        "temperature": 0.4
    }
    if options:
        default_options.update(options)
        
    # Safety hard-clip (30k chars is approx 7k-8k tokens)
    messages.append({"role": "user", "content": prompt[:30000]})
        
    response = ollama.chat(
        model=model,
        messages=messages,
        format=format,
        options=default_options
    )
    return response['message']['content']

def extract_json(text: str):
    """
    Surgically extracts the actual JSON block.
    """
    # Try finding first { and last }
    try:
        start = text.find('{')
        end = text.rfind('}')
        if start != -1 and end != -1:
            return text[start:end+1]
        
        # Fallback to lists
        start = text.find('[')
        end = text.rfind(']')
        if start != -1 and end != -1:
            return text[start:end+1]
    except:
        pass
    return text.strip()
    
def embed(text: str, model: str = EMBEDDING_MODEL):
    response = ollama.embeddings(model=model, prompt=text)
    return response['embedding']