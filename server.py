import os
os.environ["ANONYMIZED_TELEMETRY"] = "False"
from fastapi import FastAPI, BackgroundTasks
from pydantic import BaseModel
from core.loop import run_research
import uuid

app = FastAPI(title="Archivist API", version="0.1")

class ResearchRequest(BaseModel):
    question: str
    max_iterations: int = 3

class ResearchResponse(BaseModel):
    answer: str
    sources: list[str]
    iterations: int

@app.post("/research", response_model=ResearchResponse)
async def research(request: ResearchRequest):
    # Note: For long-running tasks, in a real production app you'd use a background task
    # and return a job ID. For now, we block to keep it simple as a proof-of-concept.
    print(f"API Request: {request.question}")
    result = run_research(request.question, max_iterations=request.max_iterations)
    return result

@app.get("/health")
def health():
    return {"status": "ok"}
