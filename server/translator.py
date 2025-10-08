from transformers import AutoTokenizer, AutoModelForSeq2SeqLM, pipeline
from typing import List, Tuple, Dict


MODEL_NAME = 'Helsinki-NLP/opus-mt-en-ru'


_tokenizer = None
_model = None
_pipe = None


def get_pipeline():
    global _tokenizer, _model, _pipe
    if _pipe is None:
        _tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
        _model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME)
        _pipe = pipeline('translation', model=_model, tokenizer=_tokenizer)
    return _pipe


def translate_segments(segments: List[Tuple[str, str, str]], src='en', tgt='ru') -> Dict[str, str]:
    pipe = get_pipeline()
    translations_by_id: Dict[str, str] = {}

    # Batch by simple list of texts
    texts: List[str] = [text for _, _, text in segments]
    if not texts:
        return translations_by_id

    # Some transformers pipelines accept "src_lang"/"tgt_lang"; opus-mt typically uses prefixed tokens
    # For simplicity in demo, call per-item if batch fails
    try:
        batch_results = pipe(texts)
        for (seg_id, _, _), res in zip(segments, batch_results):
            translations_by_id[seg_id] = res['translation_text']
        return translations_by_id
    except Exception:
        for seg_id, _, text in segments:
            res = pipe(text)
            translations_by_id[seg_id] = res[0]['translation_text']
        return translations_by_id