from pathlib import Path
import httpx
from datetime import datetime
from .schema import ExtractionPayload

# Hardcode the inference worker URLs
DOCKER_LLM_URL = "http://host.docker.internal:8001"
LOCAL_LLM_URL = "http://127.0.0.1:8001"
LLM_SERVICE_URL = DOCKER_LLM_URL if Path("/.dockerenv").exists() else LOCAL_LLM_URL

MODEL_ID = "mlx-community/Qwen3-8B-4bit-DWQ-053125"

_generator = None

def _get_generator():
    global _generator
    if _generator is not None: return _generator 
    
    # lazy import outlines and mlx_lm to avoid error on docker
    import outlines; import mlx_lm
    print(f"Loading MLX model with Schema Enforcement: {MODEL_ID}...")
    try:
        model = outlines.from_mlxlm(*mlx_lm.load(MODEL_ID))
        _generator = outlines.Generator(model, ExtractionPayload)
        print("✅ Constrained Model loaded successfully into Unified Memory.")
        
        return _generator
    except Exception as e:
        print(f"❌ Failed to load MLX model: {e}")
        raise RuntimeError(f"LLM Generator not initialised: {e}") from e
        

def run_local_extraction(text: str) -> ExtractionPayload:
    generator = _get_generator()
    if not generator:
        raise RuntimeError("LLM Generator is not initialized.")
    
    # get current date incase input includes terms like 'today' or 'yesterday'
    today_str = datetime.now().strftime("%A, %Y-%m-%d")
    
    prompt = f"""Extract ALL financial transactions from the user's text.
        IMPORTANT CONTEXT: Today is {today_str}. Calculate relative dates into YYYY-MM-DD.

        User Text:
        "{text}"
    """

    # The generator returns the fully validated Pydantic object directly.
    result = generator(prompt, max_tokens=4000)
    
    # parse the json result into model, both string json and direct pydantic model output
    if isinstance(result, str):
        transaction = ExtractionPayload.model_validate_json(result)
    else:
        transaction = result
    
    return transaction

def extract_transactions_from_text(text: str) -> ExtractionPayload:
    if LLM_SERVICE_URL:
        response = httpx.post(
            f"{LLM_SERVICE_URL.rstrip('/')}/extract",
            json={"text": text},
            timeout=120.0
        )
        response.raise_for_status()
        return ExtractionPayload.model_validate(response.json())
    return run_local_extraction(text)

if __name__ == "__main__":
    test_note = """8 oct 
    Lunch: 8.6
    Dinner: 8.8"""
    print(f"\n📝 Testing Input: \n\"{test_note}\"\n")
    print("🧠 Thinking (with strict schema enforcement)...\n")

    try:
        result = extract_transactions_from_text(test_note)
        print("✅ SUCCESS! Validated Pydantic Output:\n")
        print(result.model_dump_json(indent=2))
    except Exception as e:
        print("❌ ERROR:\n")
        print(str(e))