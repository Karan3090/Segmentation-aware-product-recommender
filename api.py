"""FastAPI service: GET /recommend/{customer_id}?k=10 returns segment-aware recommendations."""
import json
import os
from fastapi import FastAPI, HTTPException

with open(os.environ.get("ARTEFACTS", "outputs/artefacts.json")) as f:
    A = json.load(f)
SEEN = {c: set(v) for c, v in A["seen"].items()}
app = FastAPI(title="Segment-aware recommender")

def recommend(customer_id: str, k: int = 10):
    seg = A["segment_of"].get(customer_id)
    use_global = seg is None or seg in A["fallback"]
    ranked = A["global_ranking"] if use_global else A["segment_ranking"][str(seg)]
    seen = SEEN.get(customer_id, set())
    out = [i for i in ranked if i not in seen][:k]
    if len(out) < k:
        out += [i for i in A["global_ranking"] if i not in seen and i not in out][: k - len(out)]
    return {"customer_id": customer_id, "segment": seg, "fallback": use_global,
            "items": [{"stock_code": i, "description": A["descriptions"].get(i, "")} for i in out]}

@app.get("/health")
def health():
    return {"status": "ok", "segments": A["k"]}

@app.get("/recommend/{customer_id}")
def recommend_endpoint(customer_id: str, k: int = 10):
    if not 1 <= k <= 50:
        raise HTTPException(status_code=422, detail="k must be between 1 and 50")
    return recommend(customer_id, k)
