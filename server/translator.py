from transformers import AutoTokenizer, AutoModelForSeq2SeqLM, pipeline
from transformers import logging as hf_logging
from typing import List, Tuple, Dict
import os



MODEL_NAME = 'Helsinki-NLP/opus-mt-en-ru'  # Правильная модель


_tokenizer = None
_model = None
_pipe = None


def get_pipeline():
    global _tokenizer, _model, _pipe
    if _pipe is None:
        # Silence most HF logs
        hf_logging.set_verbosity_error()
        # Force CPU (device=-1) for predictable behavior on Windows
        _tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
        _model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME)
        _pipe = pipeline('text2text-generation', model=_model, tokenizer=_tokenizer, device=-1)
    return _pipe

def translate_segments(segments: List[Tuple[str, str, str]], src='en', tgt='ru') -> Dict[str, str]:
    pipe = get_pipeline()
    translations_by_id: Dict[str, str] = {}

    # T5 uses prefix format: "translate English to Russian: {text}"
    texts = [f"{text[:min(len(text), 200)]}" for _, _, text in segments]
    
    try:
        results = pipe(texts, batch_size=8)  # Пакетная обработка
        return {seg[0]: results[i]['generated_text'] for i, seg in enumerate(segments)}
    except Exception:
        # Fallback к последовательной обработке
        return translate_segments_fallback(segments, src, tgt)

def translate_segments_fallback(segments: List[Tuple[str, str, str]], src='en', tgt='ru') -> Dict[str, str]:
    pipe = get_pipeline()
    translations_by_id: Dict[str, str] = {}
    prefix = f"translate English to Russian: "
    for seg_id, _, text in segments:
        try:
            # Limit text length to avoid token limits
            if len(text) > 200:
                text = text[:200] + "..."
            
            result = pipe(prefix + text)
            translations_by_id[seg_id] = result[0]['generated_text']
        except Exception as e:
            print(f"Translation error for '{text}': {e}")
            # Fallback: return original text
            translations_by_id[seg_id] = text
    
    return translations_by_id