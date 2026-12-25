# -*- coding: utf-8 -*-
"""Sentiment analysis route.

By default a small TF-IDF + logistic regression model runs in plain Python
(see sentiment_model.py, and tools/train_sentiment.py for the measured scores).
SENTIMENT_BACKEND=lexicon uses the word list instead. SENTIMENT_BACKEND=transformers,
with backend/requirements-ml.txt installed, uses a HuggingFace DistilBERT model (English only).
"""

import os
import re
import unicodedata
from flask import Blueprint, request
from sentiment_model import SentimentModel

sentiment_bp = Blueprint('sentiment', __name__)

_POS = set("""good great excellent amazing awesome love loved loving best brilliant
fantastic wonderful masterpiece beautiful enjoy enjoyed fun funny perfect superb
incredible moving recommend nice like liked touching stunning bon bien super genial
excellent magnifique adore j'adore chef-d'oeuvre parfait drole""".split())
_NEG = set("""bad worst boring awful terrible hate hated poor waste disappointing
disappointed dull horrible stupid mediocre weak slow annoying mess nul mauvais
ennuyeux decevant horrible nulle pire""".split())
_NEGATORS = {"not", "no", "never", "pas", "jamais", "isn't", "wasn't", "don't", "didn't"}


def _plain(text):
    """Remove the accents: 'décevant' and 'decevant' are the same word."""
    return "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))


class _LexiconPipeline:
    """Word list. reach=1 with accents=True is the original version, kept to compare."""

    def __init__(self, reach=3, accents=False):
        self.reach, self.accents = reach, accents

    def __call__(self, text):
        words = re.findall(r"[a-zA-Z\u00C0-\u017F'\-]+", (text if self.accents else _plain(text)).lower())
        score = 0
        for i, w in enumerate(words):
            val = 1 if w in _POS else -1 if w in _NEG else 0
            if val and _NEGATORS & set(words[max(0, i - self.reach):i]):
                val = -val
            score += val
        if score > 0:
            return [{"label": "POSITIVE", "score": min(0.5 + 0.1 * score, 0.99)}]
        if score < 0:
            return [{"label": "NEGATIVE", "score": min(0.5 + 0.1 * -score, 0.99)}]
        return [{"label": "NEUTRAL", "score": 0.5}]


def _load_pipeline():
    backend = os.environ.get("SENTIMENT_BACKEND", "model").lower()
    if backend == "transformers":
        try:
            from transformers import pipeline
            return pipeline("sentiment-analysis")
        except Exception:
            pass
    return _LexiconPipeline() if backend == "lexicon" else SentimentModel()


sentiment_pipeline = _load_pipeline()


@sentiment_bp.post('/sentiment')
def analyze_sentiment():
    """Analyze the sentiment of a given text."""
    try:
        data = request.get_json(silent=True)
        if not data or not data.get("text"):
            return {"success": False, "error": "text is required", "code": "MISSING_FIELDS"}, 400
        text = data["text"]
        if not isinstance(text, str) or not text.strip():
            return {"success": False, "error": "text must be a non-empty string", "code": "INVALID_TEXT"}, 400
        if len(text) > 5000:
            return {"success": False, "error": "text must be less than 5000 characters", "code": "TEXT_TOO_LONG"}, 400
        result = sentiment_pipeline(text)[0]
        return {"success": True, "data": {"label": result["label"], "score": round(result["score"], 4), "text": text}}, 200
    except Exception as e:
        return {"success": False, "error": str(e), "code": "INTERNAL_ERROR"}, 500
