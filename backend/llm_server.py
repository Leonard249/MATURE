from fastapi import FastAPI
from pydantic import BaseModel

from src.llm import run_local_extraction

app = FastAPI(title="MATURE MLX Inference Worker")

class ExtractRequest(BaseModel):
    text: str

@app.get("/health")
def health():
    return {"status": "ready", "engine": "mlx-lm"}

@app.post("/extract")
def extract(payload: ExtractRequest):
    return run_local_extraction(payload.text)