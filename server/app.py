from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict
import os
import sys
import uvicorn

# Ensure local imports work regardless of run mode (python server/app.py or uvicorn server.app:app)
CURRENT_DIR = os.path.dirname(__file__)
if CURRENT_DIR not in sys.path:
    sys.path.append(CURRENT_DIR)

from translator import translate_segments, get_pipeline


app = FastAPI()

# Allow local development from extension/content-script
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class Segment(BaseModel):
    id: str
    role: str
    text: str


class TranslateRequest(BaseModel):
    segments: List[Segment]
    source: str = "en"
    target: str = "ru"


class TranslateResponse(BaseModel):
    translations: Dict[str, str]


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post('/translate', response_model=TranslateResponse)
def translate(req: TranslateRequest):
    print(f"Received translation request: {len(req.segments)} segments")
    print(f"Segments: {[(s.id, s.role, s.text[:50]) for s in req.segments]}")
    
    pairs = [(s.id, s.role, s.text) for s in req.segments]
    result = translate_segments(pairs, src=req.source, tgt=req.target)
    
    print(f"Translation result: {result}")
    return {"translations": result}


@app.on_event("startup")
def _warmup():
    # Pre-load model/tokenizer to avoid long first request
    try:
        _ = get_pipeline()
    except Exception:
        # Ignore warmup errors; real requests will surface errors
        pass


if __name__ == '__main__':
    uvicorn.run(app, host='0.0.0.0', port=8000)