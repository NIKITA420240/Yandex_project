from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict
from translator import translate_segments
import uvicorn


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
    pairs = [(s.id, s.role, s.text) for s in req.segments]
    result = translate_segments(pairs, src=req.source, tgt=req.target)
    return {"translations": result}


if __name__ == '__main__':
    uvicorn.run(app, host='0.0.0.0', port=8000)